"""
Table-related database models.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, Enum, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from .base import Base


class TableStatus(str, enum.Enum):
    """Table status enumeration."""
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"


class Table(Base):
    """Restaurant table model."""
    
    __tablename__ = "tables"
    
    table_number = Column(Integer, nullable=False, unique=True, index=True)
    capacity = Column(Integer, nullable=False, default=4)
    status = Column(
        Enum(TableStatus), 
        nullable=False, 
        default=TableStatus.AVAILABLE,
        index=True
    )
    device_token = Column(String(255), nullable=True, unique=True)
    qr_code = Column(Text, nullable=True)
    location_description = Column(Text, nullable=True)
    
    # Relationships
    orders = relationship("Order", back_populates="table", cascade="all, delete-orphan")
    sessions = relationship("TableSession", back_populates="table", cascade="all, delete-orphan")
    notifications = relationship("WaiterNotification", back_populates="table", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Table(number={self.table_number}, status={self.status})>"
    
    @property
    def is_available(self) -> bool:
        """Check if table is available."""
        return self.status == TableStatus.AVAILABLE
    
    @property
    def is_occupied(self) -> bool:
        """Check if table is occupied."""
        return self.status == TableStatus.OCCUPIED
    
    @property
    def current_session(self) -> Optional["TableSession"]:
        """Get current active session."""
        for session in self.sessions:
            if session.session_end is None:
                return session
        return None
    
    @property
    def active_orders_count(self) -> int:
        """Get count of active orders."""
        return len([order for order in self.orders if order.is_active])


class TableSession(Base):
    """Table session model for tracking table occupancy."""
    
    __tablename__ = "table_sessions"
    
    table_id = Column(UUID(as_uuid=True), ForeignKey("tables.id"), nullable=False)
    session_start = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    session_end = Column(DateTime(timezone=True), nullable=True)
    customer_count = Column(Integer, nullable=True)
    total_orders = Column(Integer, nullable=False, default=0)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0)
    assigned_waiter_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    
    # Relationships
    table = relationship("Table", back_populates="sessions")
    assigned_waiter = relationship("User", foreign_keys=[assigned_waiter_id])
    
    def __repr__(self) -> str:
        return f"<TableSession(table_id={self.table_id}, start={self.session_start})>"
    
    @property
    def is_active(self) -> bool:
        """Check if session is currently active."""
        return self.session_end is None
    
    @property
    def duration_minutes(self) -> Optional[int]:
        """Get session duration in minutes."""
        if self.session_end:
            delta = self.session_end - self.session_start
            return int(delta.total_seconds() / 60)
        else:
            delta = datetime.utcnow() - self.session_start
            return int(delta.total_seconds() / 60)
    
    def end_session(self) -> None:
        """End the current session."""
        if self.session_end is None:
            self.session_end = datetime.utcnow()

