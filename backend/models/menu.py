"""
Menu-related database models.
"""

from typing import List, Optional
from sqlalchemy import Column, String, Text, Boolean, Integer, Numeric, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base


class MenuCategory(Base):
    """Menu category model."""
    
    __tablename__ = "menu_categories"
    
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    display_order = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, nullable=False, default=True)
    image_url = Column(Text, nullable=True)
    
    # Relationships
    menu_items = relationship("MenuItem", back_populates="category", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<MenuCategory(name={self.name}, active={self.is_active})>"
    
    @property
    def available_items_count(self) -> int:
        """Get count of available menu items in this category."""
        return len([item for item in self.menu_items if item.is_available])
    
    @property
    def featured_items(self) -> List["MenuItem"]:
        """Get featured items in this category."""
        return [item for item in self.menu_items if item.is_featured and item.is_available]


class MenuItem(Base):
    """Menu item model."""
    
    __tablename__ = "menu_items"
    
    category_id = Column(UUID(as_uuid=True), ForeignKey("menu_categories.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    image_url = Column(Text, nullable=True)
    is_available = Column(Boolean, nullable=False, default=True)
    is_featured = Column(Boolean, nullable=False, default=False)
    preparation_time = Column(Integer, nullable=False, default=15)  # in minutes
    allergens = Column(ARRAY(String), nullable=True)
    dietary_info = Column(ARRAY(String), nullable=True)
    display_order = Column(Integer, nullable=False, default=0)
    
    # Relationships
    category = relationship("MenuCategory", back_populates="menu_items")
    order_items = relationship("OrderItem", back_populates="menu_item")
    
    def __repr__(self) -> str:
        return f"<MenuItem(name={self.name}, price={self.price}, available={self.is_available})>"
    
    @property
    def price_formatted(self) -> str:
        """Get formatted price string."""
        return f"${self.price:.2f}"
    
    @property
    def has_allergens(self) -> bool:
        """Check if item has allergen information."""
        return self.allergens is not None and len(self.allergens) > 0
    
    @property
    def is_vegetarian(self) -> bool:
        """Check if item is vegetarian."""
        return self.dietary_info and "vegetarian" in self.dietary_info
    
    @property
    def is_vegan(self) -> bool:
        """Check if item is vegan."""
        return self.dietary_info and "vegan" in self.dietary_info
    
    @property
    def is_gluten_free(self) -> bool:
        """Check if item is gluten-free."""
        return self.dietary_info and "gluten-free" in self.dietary_info
    
    def add_allergen(self, allergen: str) -> None:
        """Add an allergen to the item."""
        if self.allergens is None:
            self.allergens = []
        if allergen not in self.allergens:
            self.allergens.append(allergen)
    
    def remove_allergen(self, allergen: str) -> None:
        """Remove an allergen from the item."""
        if self.allergens and allergen in self.allergens:
            self.allergens.remove(allergen)
    
    def add_dietary_info(self, info: str) -> None:
        """Add dietary information to the item."""
        if self.dietary_info is None:
            self.dietary_info = []
        if info not in self.dietary_info:
            self.dietary_info.append(info)
    
    def remove_dietary_info(self, info: str) -> None:
        """Remove dietary information from the item."""
        if self.dietary_info and info in self.dietary_info:
            self.dietary_info.remove(info)

