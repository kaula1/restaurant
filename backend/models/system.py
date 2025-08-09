"""
System-related database models.
"""

from typing import Optional, Any, Union
from sqlalchemy import Column, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import json

from .base import Base


class SystemSetting(Base):
    """System settings model."""
    
    __tablename__ = "system_settings"
    
    key = Column(String(100), nullable=False, unique=True, index=True)
    value = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    updated_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    updated_by_user = relationship("User", foreign_keys=[updated_by_user_id], back_populates="system_setting_updates")
    
    def __repr__(self) -> str:
        return f"<SystemSetting(key={self.key}, value={self.value[:50]}...)>"
    
    @property
    def updated_by_name(self) -> Optional[str]:
        """Get name of user who last updated this setting."""
        return self.updated_by_user.display_name if self.updated_by_user else None
    
    def get_value_as_type(self, value_type: type = str) -> Any:
        """Get value converted to specified type."""
        try:
            if value_type == bool:
                return self.value.lower() in ('true', '1', 'yes', 'on')
            elif value_type == int:
                return int(self.value)
            elif value_type == float:
                return float(self.value)
            elif value_type == dict or value_type == list:
                return json.loads(self.value)
            else:
                return self.value
        except (ValueError, json.JSONDecodeError):
            return None
    
    def set_value_from_type(self, value: Any) -> None:
        """Set value from any type, converting to string."""
        if isinstance(value, (dict, list)):
            self.value = json.dumps(value)
        elif isinstance(value, bool):
            self.value = str(value).lower()
        else:
            self.value = str(value)
    
    @classmethod
    def get_setting(cls, session, key: str, default: Any = None, value_type: type = str) -> Any:
        """Get a setting value by key."""
        setting = session.query(cls).filter(cls.key == key).first()
        if setting:
            return setting.get_value_as_type(value_type)
        return default
    
    @classmethod
    def set_setting(
        cls, 
        session, 
        key: str, 
        value: Any, 
        description: str = None,
        user_id: str = None
    ) -> "SystemSetting":
        """Set a setting value by key."""
        setting = session.query(cls).filter(cls.key == key).first()
        if setting:
            setting.set_value_from_type(value)
            if description:
                setting.description = description
            if user_id:
                setting.updated_by_user_id = user_id
        else:
            setting = cls(
                key=key,
                value=str(value) if not isinstance(value, (dict, list)) else json.dumps(value),
                description=description,
                updated_by_user_id=user_id
            )
            session.add(setting)
        
        return setting
    
    @classmethod
    def get_restaurant_settings(cls, session) -> dict:
        """Get all restaurant-related settings."""
        settings = session.query(cls).filter(
            cls.key.in_([
                'restaurant_name',
                'tax_rate',
                'service_charge',
                'currency',
                'timezone',
                'order_timeout',
                'max_table_capacity'
            ])
        ).all()
        
        return {setting.key: setting.get_value_as_type() for setting in settings}
    
    @classmethod
    def get_notification_settings(cls, session) -> dict:
        """Get all notification-related settings."""
        settings = session.query(cls).filter(
            cls.key.in_([
                'enable_notifications',
                'notification_sound',
                'notification_vibration',
                'auto_assign_waiters'
            ])
        ).all()
        
        return {setting.key: setting.get_value_as_type() for setting in settings}
    
    @classmethod
    def get_app_settings(cls, session) -> dict:
        """Get all app-related settings."""
        settings = session.query(cls).filter(
            cls.key.in_([
                'enable_offline_mode',
                'sync_interval',
                'cache_duration',
                'max_file_size',
                'allowed_file_types'
            ])
        ).all()
        
        return {setting.key: setting.get_value_as_type() for setting in settings}
    
    @classmethod
    def initialize_default_settings(cls, session) -> None:
        """Initialize default system settings."""
        default_settings = [
            ('restaurant_name', 'The Golden Fork', 'Name of the restaurant'),
            ('tax_rate', '0.10', 'Tax rate as decimal (10%)'),
            ('service_charge', '0.05', 'Service charge as decimal (5%)'),
            ('currency', 'USD', 'Currency code'),
            ('timezone', 'America/New_York', 'Restaurant timezone'),
            ('order_timeout', '30', 'Order timeout in minutes'),
            ('kitchen_display_refresh', '5', 'Kitchen display refresh interval in seconds'),
            ('max_table_capacity', '12', 'Maximum capacity per table'),
            ('enable_notifications', 'true', 'Enable push notifications'),
            ('enable_offline_mode', 'true', 'Enable offline mode for table apps'),
            ('auto_assign_waiters', 'true', 'Automatically assign waiters to orders'),
            ('notification_sound', 'true', 'Enable notification sounds'),
            ('notification_vibration', 'true', 'Enable notification vibration'),
            ('sync_interval', '30', 'Data sync interval in seconds'),
            ('cache_duration', '300', 'Cache duration in seconds'),
            ('max_file_size', '10', 'Maximum file size in MB'),
            ('allowed_file_types', '["jpg", "jpeg", "png", "gif", "webp"]', 'Allowed file types for uploads'),
        ]
        
        for key, value, description in default_settings:
            existing = session.query(cls).filter(cls.key == key).first()
            if not existing:
                setting = cls(key=key, value=value, description=description)
                session.add(setting)
        
        session.commit()

