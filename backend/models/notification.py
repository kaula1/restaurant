"""
Notification-related database models.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Text, Boolean, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from .base import Base


class NotificationType(str, enum.Enum):
    """Notification type enumeration."""
    ORDER_PLACED = "order_placed"
    WAITER_CALLED = "waiter_called"
    BILL_REQUESTED = "bill_requested"
    ORDER_READY = "order_ready"


class WaiterNotification(Base):
    """Waiter notification model."""
    
    __tablename__ = "waiter_notifications"
    
    table_id = Column(UUID(as_uuid=True), ForeignKey("tables.id"), nullable=False)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    type = Column(Enum(NotificationType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    is_urgent = Column(Boolean, nullable=False, default=False)
    assigned_waiter_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    table = relationship("Table", back_populates="notifications")
    order = relationship("Order", back_populates="notifications")
    assigned_waiter = relationship("User", foreign_keys=[assigned_waiter_id], back_populates="notifications")
    
    def __repr__(self) -> str:
        return f"<WaiterNotification(type={self.type}, table_id={self.table_id}, read={self.is_read})>"
    
    @property
    def table_number(self) -> Optional[int]:
        """Get table number."""
        return self.table.table_number if self.table else None
    
    @property
    def order_number(self) -> Optional[str]:
        """Get order number."""
        return self.order.order_number if self.order else None
    
    @property
    def waiter_name(self) -> Optional[str]:
        """Get assigned waiter name."""
        return self.assigned_waiter.display_name if self.assigned_waiter else None
    
    @property
    def age_minutes(self) -> int:
        """Get notification age in minutes."""
        delta = datetime.utcnow() - self.created_at
        return int(delta.total_seconds() / 60)
    
    @property
    def is_recent(self) -> bool:
        """Check if notification is recent (less than 5 minutes old)."""
        return self.age_minutes < 5
    
    @property
    def is_old(self) -> bool:
        """Check if notification is old (more than 30 minutes old)."""
        return self.age_minutes > 30
    
    @property
    def priority_score(self) -> int:
        """Get priority score for sorting notifications."""
        score = 0
        
        # Urgent notifications get higher priority
        if self.is_urgent:
            score += 100
        
        # Unread notifications get higher priority
        if not self.is_read:
            score += 50
        
        # Recent notifications get higher priority
        if self.is_recent:
            score += 25
        
        # Different types have different priorities
        type_priorities = {
            NotificationType.ORDER_READY: 20,
            NotificationType.WAITER_CALLED: 15,
            NotificationType.ORDER_PLACED: 10,
            NotificationType.BILL_REQUESTED: 5,
        }
        score += type_priorities.get(self.type, 0)
        
        # Subtract age to prioritize newer notifications
        score -= self.age_minutes
        
        return score
    
    def mark_as_read(self, user_id: Optional[str] = None) -> None:
        """Mark notification as read."""
        if not self.is_read:
            self.is_read = True
            self.read_at = datetime.utcnow()
            if user_id and not self.assigned_waiter_id:
                self.assigned_waiter_id = user_id
    
    def mark_as_unread(self) -> None:
        """Mark notification as unread."""
        self.is_read = False
        self.read_at = None
    
    def set_urgent(self, urgent: bool = True) -> None:
        """Set notification urgency."""
        self.is_urgent = urgent
    
    @classmethod
    def create_order_notification(
        cls, 
        table_id: str, 
        order_id: str, 
        table_number: int,
        waiter_id: Optional[str] = None
    ) -> "WaiterNotification":
        """Create a new order notification."""
        return cls(
            table_id=table_id,
            order_id=order_id,
            type=NotificationType.ORDER_PLACED,
            title=f"New Order - Table {table_number}",
            message=f"A new order has been placed at table {table_number}",
            assigned_waiter_id=waiter_id,
            is_urgent=False
        )
    
    @classmethod
    def create_waiter_call_notification(
        cls, 
        table_id: str, 
        table_number: int,
        waiter_id: Optional[str] = None,
        message: str = None
    ) -> "WaiterNotification":
        """Create a waiter call notification."""
        default_message = f"Table {table_number} is requesting assistance"
        return cls(
            table_id=table_id,
            type=NotificationType.WAITER_CALLED,
            title=f"Waiter Requested - Table {table_number}",
            message=message or default_message,
            assigned_waiter_id=waiter_id,
            is_urgent=True
        )
    
    @classmethod
    def create_bill_request_notification(
        cls, 
        table_id: str, 
        table_number: int,
        waiter_id: Optional[str] = None
    ) -> "WaiterNotification":
        """Create a bill request notification."""
        return cls(
            table_id=table_id,
            type=NotificationType.BILL_REQUESTED,
            title=f"Bill Requested - Table {table_number}",
            message=f"Table {table_number} has requested the bill",
            assigned_waiter_id=waiter_id,
            is_urgent=True
        )
    
    @classmethod
    def create_order_ready_notification(
        cls, 
        table_id: str, 
        order_id: str,
        table_number: int,
        order_number: str,
        waiter_id: Optional[str] = None
    ) -> "WaiterNotification":
        """Create an order ready notification."""
        return cls(
            table_id=table_id,
            order_id=order_id,
            type=NotificationType.ORDER_READY,
            title=f"Order Ready - Table {table_number}",
            message=f"Order {order_number} is ready for service at table {table_number}",
            assigned_waiter_id=waiter_id,
            is_urgent=True
        )

