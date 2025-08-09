"""
Rate limiting middleware to prevent abuse.
"""

import time
from typing import Dict, Tuple
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

from config import settings

logger = structlog.get_logger()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting requests."""
    
    def __init__(self, app, requests_per_minute: int = None, window_seconds: int = None):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute or settings.rate_limit_requests
        self.window_seconds = window_seconds or settings.rate_limit_window
        self.request_counts: Dict[str, Tuple[int, float]] = {}
        
        # Different limits for different endpoints
        self.endpoint_limits = {
            "/api/v1/auth/login": (5, 300),  # 5 requests per 5 minutes
            "/api/v1/orders/create": (10, 60),  # 10 orders per minute
            "/api/v1/notifications/create": (20, 60),  # 20 notifications per minute
        }
    
    async def dispatch(self, request: Request, call_next):
        """Process request and check rate limits."""
        # Skip rate limiting for health checks
        if request.url.path.startswith("/health"):
            return await call_next(request)
        
        # Get client identifier
        client_id = self._get_client_id(request)
        
        # Get rate limit for this endpoint
        limit, window = self._get_rate_limit(request.url.path)
        
        # Check rate limit
        if not self._is_allowed(client_id, limit, window):
            logger.warning("Rate limit exceeded", 
                          client_id=client_id,
                          path=request.url.path,
                          limit=limit,
                          window=window)
            
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Maximum {limit} requests per {window} seconds.",
                headers={"Retry-After": str(window)}
            )
        
        # Record the request
        self._record_request(client_id)
        
        return await call_next(request)
    
    def _get_client_id(self, request: Request) -> str:
        """Get client identifier for rate limiting."""
        # Try to get user ID if authenticated
        if hasattr(request.state, "user_id"):
            return f"user:{request.state.user_id}"
        
        # Try to get device token for table devices
        if hasattr(request.state, "device_token"):
            return f"device:{request.state.device_token}"
        
        # Fallback to IP address
        client_ip = request.client.host
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        
        return f"ip:{client_ip}"
    
    def _get_rate_limit(self, path: str) -> Tuple[int, int]:
        """Get rate limit for specific endpoint."""
        # Check for specific endpoint limits
        for endpoint, (limit, window) in self.endpoint_limits.items():
            if path.startswith(endpoint):
                return limit, window
        
        # Default rate limit
        return self.requests_per_minute, self.window_seconds
    
    def _is_allowed(self, client_id: str, limit: int, window: int) -> bool:
        """Check if request is allowed based on rate limit."""
        current_time = time.time()
        
        if client_id not in self.request_counts:
            return True
        
        count, first_request_time = self.request_counts[client_id]
        
        # If window has passed, reset counter
        if current_time - first_request_time > window:
            return True
        
        # Check if limit is exceeded
        return count < limit
    
    def _record_request(self, client_id: str) -> None:
        """Record a request for rate limiting."""
        current_time = time.time()
        
        if client_id not in self.request_counts:
            self.request_counts[client_id] = (1, current_time)
        else:
            count, first_request_time = self.request_counts[client_id]
            
            # If window has passed, reset counter
            if current_time - first_request_time > self.window_seconds:
                self.request_counts[client_id] = (1, current_time)
            else:
                self.request_counts[client_id] = (count + 1, first_request_time)
    
    def _cleanup_old_entries(self) -> None:
        """Clean up old entries to prevent memory leaks."""
        current_time = time.time()
        expired_clients = []
        
        for client_id, (count, first_request_time) in self.request_counts.items():
            if current_time - first_request_time > self.window_seconds * 2:
                expired_clients.append(client_id)
        
        for client_id in expired_clients:
            del self.request_counts[client_id]
    
    async def periodic_cleanup(self) -> None:
        """Periodic cleanup task."""
        import asyncio
        while True:
            await asyncio.sleep(300)  # Clean up every 5 minutes
            self._cleanup_old_entries()


class AdaptiveRateLimitMiddleware(RateLimitMiddleware):
    """Advanced rate limiting with adaptive limits based on system load."""
    
    def __init__(self, app):
        super().__init__(app)
        self.system_load = 0.0
        self.adaptive_factor = 1.0
    
    def _get_rate_limit(self, path: str) -> Tuple[int, int]:
        """Get adaptive rate limit based on system load."""
        base_limit, window = super()._get_rate_limit(path)
        
        # Adjust limit based on system load
        adjusted_limit = int(base_limit * self.adaptive_factor)
        
        return max(1, adjusted_limit), window
    
    def update_system_load(self, load: float) -> None:
        """Update system load factor."""
        self.system_load = load
        
        # Adjust rate limit factor based on load
        if load > 0.8:
            self.adaptive_factor = 0.5  # Reduce limits by 50%
        elif load > 0.6:
            self.adaptive_factor = 0.7  # Reduce limits by 30%
        elif load > 0.4:
            self.adaptive_factor = 0.9  # Reduce limits by 10%
        else:
            self.adaptive_factor = 1.0  # Normal limits


# Utility functions for manual rate limiting
def check_rate_limit(client_id: str, limit: int, window: int) -> bool:
    """Check rate limit for a specific client."""
    # This would typically use Redis or another persistent store
    # For now, using in-memory storage (not recommended for production)
    pass


def record_request(client_id: str) -> None:
    """Record a request for rate limiting."""
    # This would typically use Redis or another persistent store
    pass

