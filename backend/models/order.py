"""
Order-related database models.
"""

from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy import Column, String, Text, Integer, Numeric, Enum, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from .base import Base


class OrderStatus(str, enum.Enum):
    """Order status enumeration."""
    PENDING = "pending"
    RECEIVED = "received"
    IN_KITCHEN = "in_kitchen"
    READY = "ready"
    SERVED = "served"
    CANCELLED = "cancelled"


class Order(Base):
    """Order model."""
    
    __tablename__ = "orders"
    
    table_id = Column(UUID(as_uuid=True), ForeignKey("tables.id"), nullable=False)
    order_number = Column(String(20), nullable=False, unique=True, index=True)
    status = Column(Enum(OrderStatus), nullable=False, default=OrderStatus.PENDING, index=True)
    total_amount = Column(Numeric(10, 2), nullable=False, default=0)
    tax_amount = Column(Numeric(10, 2), nullable=False, default=0)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0)
    final_amount = Column(Numeric(10, 2), nullable=False, default=0)
    special_instructions = Column(Text, nullable=True)
    estimated_completion_time = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    assigned_waiter_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    table = relationship("Table", back_populates="orders")
    assigned_waiter = relationship("User", foreign_keys=[assigned_waiter_id], back_populates="assigned_orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")
    notifications = relationship("WaiterNotification", back_populates="order", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Order(number={self.order_number}, status={self.status}, total={self.final_amount})>"
    
    @property
    def is_active(self) -> bool:
        """Check if order is active (not served or cancelled)."""
        return self.status not in [OrderStatus.SERVED, OrderStatus.CANCELLED]
    
    @property
    def is_completed(self) -> bool:
        """Check if order is completed."""
        return self.status == OrderStatus.SERVED
    
    @property
    def is_cancelled(self) -> bool:
        """Check if order is cancelled."""
        return self.status == OrderStatus.CANCELLED
    
    @property
    def items_count(self) -> int:
        """Get total number of items in the order."""
        return sum(item.quantity for item in self.order_items)
    
    @property
    def estimated_wait_time(self) -> Optional[int]:
        """Get estimated wait time in minutes."""
        if self.estimated_completion_time:
            delta = self.estimated_completion_time - datetime.utcnow()
            return max(0, int(delta.total_seconds() / 60))
        return None
    
    @property
    def preparation_time_minutes(self) -> int:
        """Calculate total preparation time based on items."""
        if not self.order_items:
            return 0
        return max(item.menu_item.preparation_time for item in self.order_items if item.menu_item)
    
    @property
    def subtotal(self) -> float:
        """Get subtotal (before tax and discount)."""
        return float(self.total_amount)
    
    @property
    def tax_total(self) -> float:
        """Get tax amount."""
        return float(self.tax_amount)
    
    @property
    def discount_total(self) -> float:
        """Get discount amount."""
        return float(self.discount_amount)
    
    @property
    def grand_total(self) -> float:
        """Get final amount."""
        return float(self.final_amount)
    
    def calculate_totals(self, tax_rate: float = 0.10, service_charge_rate: float = 0.05) -> None:
        """Calculate order totals."""
        # Calculate subtotal from items
        subtotal = sum(float(item.total_price) for item in self.order_items)
        self.total_amount = subtotal
        
        # Calculate tax
        self.tax_amount = subtotal * tax_rate
        
        # Calculate final amount
        self.final_amount = subtotal + self.tax_amount - self.discount_amount
    
    def update_status(self, new_status: OrderStatus, user_id: Optional[str] = None) -> None:
        """Update order status and create history entry."""
        old_status = self.status
        self.status = new_status
        
        # Set completion time if order is served
        if new_status == OrderStatus.SERVED:
            self.completed_at = datetime.utcnow()
        
        # Estimate completion time for kitchen orders
        if new_status == OrderStatus.IN_KITCHEN:
            self.estimated_completion_time = datetime.utcnow() + timedelta(minutes=self.preparation_time_minutes)
    
    def add_item(self, menu_item_id: str, quantity: int, unit_price: float, special_instructions: str = None) -> "OrderItem":
        """Add an item to the order."""
        order_item = OrderItem(
            order_id=self.id,
            menu_item_id=menu_item_id,
            quantity=quantity,
            unit_price=unit_price,
            total_price=quantity * unit_price,
            special_instructions=special_instructions
        )
        self.order_items.append(order_item)
        return order_item
    
    def remove_item(self, order_item_id: str) -> bool:
        """Remove an item from the order."""
        for item in self.order_items:
            if str(item.id) == order_item_id:
                self.order_items.remove(item)
                return True
        return False
    
    def cancel(self, reason: str = None) -> None:
        """Cancel the order."""
        self.status = OrderStatus.CANCELLED
        if reason:
            self.special_instructions = f"{self.special_instructions or ''}\nCancellation reason: {reason}".strip()


class OrderItem(Base):
    """Order item model."""
    
    __tablename__ = "order_items"
    
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    menu_item_id = Column(UUID(as_uuid=True), ForeignKey("menu_items.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    special_instructions = Column(Text, nullable=True)
    status = Column(Enum(OrderStatus), nullable=False, default=OrderStatus.PENDING)
    
    # Relationships
    order = relationship("Order", back_populates="order_items")
    menu_item = relationship("MenuItem", back_populates="order_items")
    
    def __repr__(self) -> str:
        return f"<OrderItem(order_id={self.order_id}, quantity={self.quantity}, price={self.total_price})>"
    
    @property
    def item_name(self) -> str:
        """Get menu item name."""
        return self.menu_item.name if self.menu_item else "Unknown Item"
    
    @property
    def unit_price_float(self) -> float:
        """Get unit price as float."""
        return float(self.unit_price)
    
    @property
    def total_price_float(self) -> float:
        """Get total price as float."""
        return float(self.total_price)
    
    def update_quantity(self, new_quantity: int) -> None:
        """Update item quantity and recalculate total."""
        self.quantity = new_quantity
        self.total_price = self.unit_price * new_quantity
    
    def update_price(self, new_unit_price: float) -> None:
        """Update unit price and recalculate total."""
        self.unit_price = new_unit_price
        self.total_price = new_unit_price * self.quantity


class OrderStatusHistory(Base):
    """Order status history model for audit trail."""
    
    __tablename__ = "order_status_history"
    
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    previous_status = Column(Enum(OrderStatus), nullable=True)
    new_status = Column(Enum(OrderStatus), nullable=False)
    changed_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    
    # Relationships
    order = relationship("Order", back_populates="status_history")
    changed_by_user = relationship("User", foreign_keys=[changed_by_user_id], back_populates="order_status_changes")
    
    def __repr__(self) -> str:
        return f"<OrderStatusHistory(order_id={self.order_id}, {self.previous_status} -> {self.new_status})>"
    
    @property
    def status_change_description(self) -> str:
        """Get human-readable status change description."""
        if self.previous_status:
            return f"Changed from {self.previous_status.value} to {self.new_status.value}"
        else:
            return f"Set to {self.new_status.value}"
    
    @property
    def changed_by_name(self) -> str:
        """Get name of user who made the change."""
        return self.changed_by_user.display_name if self.changed_by_user else "System"

