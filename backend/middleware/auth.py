"""
Authentication middleware for JWT token validation.
"""

import jwt
from typing import Optional
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

from config import settings
from services.supabase_service import supabase_service

logger = structlog.get_logger()
security = HTTPBearer(auto_error=False)


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware for handling authentication."""
    
    # Routes that don't require authentication
    PUBLIC_ROUTES = {
        "/",
        "/health",
        "/health/",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/v1",
        "/api/v1/",
    }
    
    # Routes that allow anonymous access (for table screens)
    ANONYMOUS_ROUTES = {
        "/api/v1/menu",
        "/api/v1/tables/authenticate",
        "/api/v1/orders/create",
        "/api/v1/notifications/create",
    }
    
    async def dispatch(self, request: Request, call_next):
        """Process request and validate authentication."""
        path = request.url.path
        method = request.method
        
        # Skip authentication for public routes
        if path in self.PUBLIC_ROUTES or path.startswith("/health"):
            return await call_next(request)
        
        # Skip authentication for anonymous routes (table screens)
        if any(path.startswith(route) for route in self.ANONYMOUS_ROUTES):
            # For table screen routes, validate device token if present
            device_token = request.headers.get("X-Device-Token")
            if device_token:
                table_number = request.headers.get("X-Table-Number")
                if table_number:
                    # Validate device token
                    is_valid = await self._validate_device_token(device_token, int(table_number))
                    if is_valid:
                        request.state.device_token = device_token
                        request.state.table_number = int(table_number)
                        request.state.is_table_device = True
            
            return await call_next(request)
        
        # Extract and validate JWT token
        authorization = request.headers.get("Authorization")
        if not authorization:
            logger.warning("Missing authorization header", path=path, method=method)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header required"
            )
        
        try:
            # Extract token from Bearer header
            scheme, token = authorization.split(" ", 1)
            if scheme.lower() != "bearer":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication scheme"
                )
            
            # Validate token
            user_data = await self._validate_jwt_token(token)
            if not user_data:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired token"
                )
            
            # Add user data to request state
            request.state.user = user_data
            request.state.user_id = user_data.get("sub")
            request.state.is_authenticated = True
            request.state.is_table_device = False
            
            logger.info("User authenticated", 
                       user_id=user_data.get("sub"),
                       email=user_data.get("email"),
                       path=path)
            
        except ValueError:
            logger.warning("Invalid authorization header format", path=path, method=method)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format"
            )
        except jwt.ExpiredSignatureError:
            logger.warning("Expired JWT token", path=path, method=method)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError as e:
            logger.warning("Invalid JWT token", error=str(e), path=path, method=method)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        except Exception as e:
            logger.error("Authentication error", error=str(e), path=path, method=method)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication service error"
            )
        
        return await call_next(request)
    
    async def _validate_jwt_token(self, token: str) -> Optional[dict]:
        """Validate JWT token."""
        try:
            # First try to validate with Supabase
            result = await supabase_service.verify_token(token)
            if result["success"]:
                return {
                    "sub": result["user"].id,
                    "email": result["user"].email,
                    "user_metadata": result["user"].user_metadata
                }
            
            # Fallback to local JWT validation
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            
            return payload
            
        except Exception as e:
            logger.error("Token validation failed", error=str(e))
            return None
    
    async def _validate_device_token(self, device_token: str, table_number: int) -> bool:
        """Validate device token for table screens."""
        try:
            # Query Supabase to validate device token
            response = await supabase_service.select(
                "tables",
                "id, table_number, status",
                {
                    "device_token": device_token,
                    "table_number": table_number
                }
            )
            
            if response["success"] and response["data"]:
                table = response["data"][0]
                # Check if table is not in maintenance
                return table["status"] != "maintenance"
            
            return False
            
        except Exception as e:
            logger.error("Device token validation failed", error=str(e))
            return False


def get_current_user(request: Request) -> dict:
    """Get current authenticated user from request."""
    if not hasattr(request.state, "user"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return request.state.user


def get_current_user_id(request: Request) -> str:
    """Get current user ID from request."""
    if not hasattr(request.state, "user_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return request.state.user_id


def is_table_device(request: Request) -> bool:
    """Check if request is from a table device."""
    return getattr(request.state, "is_table_device", False)


def get_table_info(request: Request) -> dict:
    """Get table information from request."""
    if not is_table_device(request):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a table device"
        )
    
    return {
        "device_token": request.state.device_token,
        "table_number": request.state.table_number
    }


def require_role(allowed_roles: list):
    """Decorator to require specific user roles."""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            user = get_current_user(request)
            user_role = user.get("role")
            
            if user_role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions. Required roles: {allowed_roles}"
                )
            
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator


def require_admin(func):
    """Decorator to require admin role."""
    return require_role(["admin"])(func)


def require_waiter_or_admin(func):
    """Decorator to require waiter or admin role."""
    return require_role(["waiter", "admin"])(func)


def require_staff(func):
    """Decorator to require any staff role."""
    return require_role(["waiter", "admin", "kitchen"])(func)

