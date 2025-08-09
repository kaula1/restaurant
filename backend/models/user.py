"""
User-related database models.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, String, Boolean, Enum, DateTime
from sqlalchemy.orm import relationship
import enum

from .base import Base


class UserRole(str, enum.Enum):
    """User role enumeration."""
    ADMIN = "admin"
    WAITER = "waiter"
    KITCHEN = "kitchen"


class User(Base):
    """User model for authentication and authorization."""
    
    __tablename__ = "users"
    
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.WAITER)
    is_active = Column(Boolean, nullable=False, default=True)
    phone_number = Column(String(20), nullable=True)
    fcm_token = Column(String(255), nullable=True)  # Firebase Cloud Messaging token
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    assigned_orders = relationship("Order", foreign_keys="Order.assigned_waiter_id", back_populates="assigned_waiter")
    notifications = relationship("WaiterNotification", foreign_keys="WaiterNotification.assigned_waiter_id", back_populates="assigned_waiter")
    table_sessions = relationship("TableSession", foreign_keys="TableSession.assigned_waiter_id", back_populates="assigned_waiter")
    order_status_changes = relationship("OrderStatusHistory", foreign_keys="OrderStatusHistory.changed_by_user_id", back_populates="changed_by_user")
    system_setting_updates = relationship("SystemSetting", foreign_keys="SystemSetting.updated_by_user_id", back_populates="updated_by_user")
    
    def __repr__(self) -> str:
        return f"<User(email={self.email}, role={self.role}, active={self.is_active})>"
    
    @property
    def is_admin(self) -> bool:
        """Check if user is an admin."""
        return self.role == UserRole.ADMIN
    
    @property
    def is_waiter(self) -> bool:
        """Check if user is a waiter."""
        return self.role == UserRole.WAITER
    
    @property
    def is_kitchen_staff(self) -> bool:
        """Check if user is kitchen staff."""
        return self.role == UserRole.KITCHEN
    
    @property
    def can_manage_orders(self) -> bool:
        """Check if user can manage orders."""
        return self.role in [UserRole.ADMIN, UserRole.WAITER, UserRole.KITCHEN]
    
    @property
    def can_manage_menu(self) -> bool:
        """Check if user can manage menu."""
        return self.role == UserRole.ADMIN
    
    @property
    def can_manage_users(self) -> bool:
        """Check if user can manage other users."""
        return self.role == UserRole.ADMIN
    
    @property
    def can_manage_tables(self) -> bool:
        """Check if user can manage tables."""
        return self.role in [UserRole.ADMIN, UserRole.WAITER]
    
    @property
    def active_orders_count(self) -> int:
        """Get count of active orders assigned to this user."""
        return len([order for order in self.assigned_orders if order.is_active])
    
    @property
    def unread_notifications_count(self) -> int:
        """Get count of unread notifications."""
        return len([notif for notif in self.notifications if not notif.is_read])
    
    @property
    def display_name(self) -> str:
        """Get display name for the user."""
        return self.full_name or self.email.split('@')[0]
    
    def update_last_login(self) -> None:
        """Update the last login timestamp."""
        self.last_login = datetime.utcnow()
    
    def update_fcm_token(self, token: str) -> None:
        """Update Firebase Cloud Messaging token."""
        self.fcm_token = token
    
    def deactivate(self) -> None:
        """Deactivate the user account."""
        self.is_active = False
    
    def activate(self) -> None:
        """Activate the user account."""
        self.is_active = True
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        permissions = {
            UserRole.ADMIN: [
                "manage_users", "manage_menu", "manage_tables", "manage_orders",
                "view_reports", "manage_settings", "manage_notifications"
            ],
            UserRole.WAITER: [
                "manage_tables", "manage_orders", "view_notifications", "update_order_status"
            ],
            UserRole.KITCHEN: [
                "view_orders", "update_order_status", "view_notifications"
            ]
        }
        
        user_permissions = permissions.get(self.role, [])
        return permission in user_permissions

