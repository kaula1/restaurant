"""
Custom exception classes for the Restaurant Table Ordering System.
"""

from typing import Any, Dict, Optional
from fastapi import HTTPException, status


class CustomHTTPException(HTTPException):
    """Base custom HTTP exception."""
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: Optional[Dict[str, Any]] = None,
        error_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code
        self.context = context or {}


class ValidationException(CustomHTTPException):
    """Exception for validation errors."""
    
    def __init__(
        self,
        detail: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            headers=headers,
            error_code="VALIDATION_ERROR",
            context={"field": field, "value": value}
        )


class DatabaseException(CustomHTTPException):
    """Exception for database-related errors."""
    
    def __init__(
        self,
        detail: str = "Database operation failed",
        operation: Optional[str] = None,
        table: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            headers=headers,
            error_code="DATABASE_ERROR",
            context={"operation": operation, "table": table}
        )


class AuthenticationException(CustomHTTPException):
    """Exception for authentication errors."""
    
    def __init__(
        self,
        detail: str = "Authentication failed",
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers=headers or {"WWW-Authenticate": "Bearer"},
            error_code="AUTHENTICATION_ERROR"
        )


class AuthorizationException(CustomHTTPException):
    """Exception for authorization errors."""
    
    def __init__(
        self,
        detail: str = "Insufficient permissions",
        required_role: Optional[str] = None,
        user_role: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            headers=headers,
            error_code="AUTHORIZATION_ERROR",
            context={"required_role": required_role, "user_role": user_role}
        )


class NotificationException(CustomHTTPException):
    """Exception for notification-related errors."""
    
    def __init__(
        self,
        detail: str = "Notification service error",
        notification_type: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            headers=headers,
            error_code="NOTIFICATION_ERROR",
            context={"notification_type": notification_type}
        )


class TableNotFoundException(CustomHTTPException):
    """Exception for when a table is not found."""
    
    def __init__(
        self,
        table_id: Optional[str] = None,
        table_number: Optional[int] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        detail = "Table not found"
        if table_number:
            detail = f"Table {table_number} not found"
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            headers=headers,
            error_code="TABLE_NOT_FOUND",
            context={"table_id": table_id, "table_number": table_number}
        )


class OrderNotFoundException(CustomHTTPException):
    """Exception for when an order is not found."""
    
    def __init__(
        self,
        order_id: Optional[str] = None,
        order_number: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        detail = "Order not found"
        if order_number:
            detail = f"Order {order_number} not found"
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            headers=headers,
            error_code="ORDER_NOT_FOUND",
            context={"order_id": order_id, "order_number": order_number}
        )


class MenuItemNotFoundException(CustomHTTPException):
    """Exception for when a menu item is not found."""
    
    def __init__(
        self,
        item_id: Optional[str] = None,
        item_name: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        detail = "Menu item not found"
        if item_name:
            detail = f"Menu item '{item_name}' not found"
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            headers=headers,
            error_code="MENU_ITEM_NOT_FOUND",
            context={"item_id": item_id, "item_name": item_name}
        )


class UserNotFoundException(CustomHTTPException):
    """Exception for when a user is not found."""
    
    def __init__(
        self,
        user_id: Optional[str] = None,
        email: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        detail = "User not found"
        if email:
            detail = f"User with email '{email}' not found"
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            headers=headers,
            error_code="USER_NOT_FOUND",
            context={"user_id": user_id, "email": email}
        )


class TableOccupiedException(CustomHTTPException):
    """Exception for when a table is already occupied."""
    
    def __init__(
        self,
        table_number: int,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Table {table_number} is already occupied",
            headers=headers,
            error_code="TABLE_OCCUPIED",
            context={"table_number": table_number}
        )


class OrderAlreadyCompletedException(CustomHTTPException):
    """Exception for when trying to modify a completed order."""
    
    def __init__(
        self,
        order_number: str,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Order {order_number} is already completed",
            headers=headers,
            error_code="ORDER_ALREADY_COMPLETED",
            context={"order_number": order_number}
        )


class InsufficientInventoryException(CustomHTTPException):
    """Exception for when there's insufficient inventory."""
    
    def __init__(
        self,
        item_name: str,
        requested_quantity: int,
        available_quantity: int,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Insufficient inventory for {item_name}. Requested: {requested_quantity}, Available: {available_quantity}",
            headers=headers,
            error_code="INSUFFICIENT_INVENTORY",
            context={
                "item_name": item_name,
                "requested_quantity": requested_quantity,
                "available_quantity": available_quantity
            }
        )


class InvalidOrderStatusException(CustomHTTPException):
    """Exception for invalid order status transitions."""
    
    def __init__(
        self,
        current_status: str,
        requested_status: str,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change order status from {current_status} to {requested_status}",
            headers=headers,
            error_code="INVALID_ORDER_STATUS",
            context={
                "current_status": current_status,
                "requested_status": requested_status
            }
        )


class DeviceTokenInvalidException(CustomHTTPException):
    """Exception for invalid device tokens."""
    
    def __init__(
        self,
        device_token: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device token",
            headers=headers,
            error_code="INVALID_DEVICE_TOKEN",
            context={"device_token": device_token[:20] + "..." if device_token else None}
        )


class RateLimitExceededException(CustomHTTPException):
    """Exception for rate limit exceeded."""
    
    def __init__(
        self,
        limit: int,
        window: int,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {limit} requests per {window} seconds",
            headers=headers or {"Retry-After": str(window)},
            error_code="RATE_LIMIT_EXCEEDED",
            context={"limit": limit, "window": window}
        )


class ServiceUnavailableException(CustomHTTPException):
    """Exception for when a service is unavailable."""
    
    def __init__(
        self,
        service_name: str,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{service_name} service is currently unavailable",
            headers=headers,
            error_code="SERVICE_UNAVAILABLE",
            context={"service_name": service_name}
        )

