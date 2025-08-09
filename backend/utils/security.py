"""
Security utilities for password hashing and JWT token management.
"""

import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from passlib.context import CryptContext
import structlog

from config import settings

logger = structlog.get_logger()

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    data: Dict[str, Any], 
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.secret_key, 
        algorithm=settings.algorithm
    )
    
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(
            token, 
            settings.secret_key, 
            algorithms=[settings.algorithm]
        )
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning("Invalid token", error=str(e))
        return None


def create_refresh_token(user_id: str) -> str:
    """Create a refresh token for long-term authentication."""
    data = {
        "sub": user_id,
        "type": "refresh"
    }
    
    # Refresh tokens last longer (7 days)
    expires_delta = timedelta(days=7)
    
    return create_access_token(data, expires_delta)


def verify_refresh_token(token: str) -> Optional[str]:
    """Verify a refresh token and return user ID."""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "refresh":
        return payload.get("sub")
    
    return None


def create_device_token(table_id: str, table_number: int) -> str:
    """Create a device token for table screens."""
    data = {
        "table_id": table_id,
        "table_number": table_number,
        "type": "device",
        "device_type": "table_screen"
    }
    
    # Device tokens last longer (30 days)
    expires_delta = timedelta(days=30)
    
    return create_access_token(data, expires_delta)


def verify_device_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify a device token and return table information."""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "device":
        return {
            "table_id": payload.get("table_id"),
            "table_number": payload.get("table_number"),
            "device_type": payload.get("device_type")
        }
    
    return None


def generate_password_reset_token(user_id: str, email: str) -> str:
    """Generate a password reset token."""
    data = {
        "sub": user_id,
        "email": email,
        "type": "password_reset"
    }
    
    # Password reset tokens expire in 1 hour
    expires_delta = timedelta(hours=1)
    
    return create_access_token(data, expires_delta)


def verify_password_reset_token(token: str) -> Optional[Dict[str, str]]:
    """Verify a password reset token."""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "password_reset":
        return {
            "user_id": payload.get("sub"),
            "email": payload.get("email")
        }
    
    return None


def generate_email_verification_token(user_id: str, email: str) -> str:
    """Generate an email verification token."""
    data = {
        "sub": user_id,
        "email": email,
        "type": "email_verification"
    }
    
    # Email verification tokens expire in 24 hours
    expires_delta = timedelta(hours=24)
    
    return create_access_token(data, expires_delta)


def verify_email_verification_token(token: str) -> Optional[Dict[str, str]]:
    """Verify an email verification token."""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "email_verification":
        return {
            "user_id": payload.get("sub"),
            "email": payload.get("email")
        }
    
    return None


def create_api_key(user_id: str, name: str, permissions: list = None) -> str:
    """Create an API key for programmatic access."""
    data = {
        "sub": user_id,
        "name": name,
        "type": "api_key",
        "permissions": permissions or []
    }
    
    # API keys don't expire by default (can be revoked)
    expires_delta = timedelta(days=365 * 10)  # 10 years
    
    return create_access_token(data, expires_delta)


def verify_api_key(token: str) -> Optional[Dict[str, Any]]:
    """Verify an API key."""
    payload = verify_token(token)
    
    if payload and payload.get("type") == "api_key":
        return {
            "user_id": payload.get("sub"),
            "name": payload.get("name"),
            "permissions": payload.get("permissions", [])
        }
    
    return None


def mask_sensitive_data(data: str, visible_chars: int = 4) -> str:
    """Mask sensitive data showing only first few characters."""
    if len(data) <= visible_chars:
        return "*" * len(data)
    
    return data[:visible_chars] + "*" * (len(data) - visible_chars)


def generate_secure_random_string(length: int = 32) -> str:
    """Generate a secure random string."""
    import secrets
    import string
    
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def validate_password_strength(password: str) -> Dict[str, Any]:
    """Validate password strength and return requirements."""
    requirements = {
        "min_length": len(password) >= 8,
        "has_uppercase": any(c.isupper() for c in password),
        "has_lowercase": any(c.islower() for c in password),
        "has_digit": any(c.isdigit() for c in password),
        "has_special": any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    }
    
    is_strong = all(requirements.values())
    
    return {
        "is_strong": is_strong,
        "requirements": requirements,
        "score": sum(requirements.values()),
        "max_score": len(requirements)
    }


def check_password_common(password: str) -> bool:
    """Check if password is in common passwords list."""
    # This is a simplified version - in production, use a comprehensive list
    common_passwords = {
        "password", "123456", "password123", "admin", "qwerty",
        "letmein", "welcome", "monkey", "1234567890", "password1"
    }
    
    return password.lower() in common_passwords


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage."""
    import re
    
    # Remove or replace dangerous characters
    filename = re.sub(r'[^\w\s-.]', '', filename)
    filename = re.sub(r'[-\s]+', '-', filename)
    
    return filename.strip('-.')


def generate_csrf_token() -> str:
    """Generate a CSRF token."""
    return generate_secure_random_string(32)


def verify_csrf_token(token: str, expected_token: str) -> bool:
    """Verify CSRF token."""
    return token == expected_token

