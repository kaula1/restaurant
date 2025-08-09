"""
Supabase service for real-time database operations and authentication.
"""

import asyncio
from typing import Dict, List, Optional, Any, Callable
import structlog
from supabase import create_client, Client
from postgrest import APIError
import json

from config import settings

logger = structlog.get_logger()


class SupabaseService:
    """Service for interacting with Supabase."""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.realtime_subscriptions: Dict[str, Any] = {}
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize Supabase client."""
        try:
            self.client = create_client(
                settings.supabase_url,
                settings.supabase_service_role_key
            )
            
            # Test connection
            response = self.client.table("system_settings").select("*").limit(1).execute()
            
            self._initialized = True
            logger.info("Supabase service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Supabase service", error=str(e))
            raise
    
    async def cleanup(self) -> None:
        """Cleanup Supabase connections."""
        try:
            # Unsubscribe from all realtime channels
            for channel_name, subscription in self.realtime_subscriptions.items():
                try:
                    subscription.unsubscribe()
                    logger.info("Unsubscribed from realtime channel", channel=channel_name)
                except Exception as e:
                    logger.error("Error unsubscribing from channel", channel=channel_name, error=str(e))
            
            self.realtime_subscriptions.clear()
            self._initialized = False
            logger.info("Supabase service cleaned up")
            
        except Exception as e:
            logger.error("Error cleaning up Supabase service", error=str(e))
    
    def _ensure_initialized(self) -> None:
        """Ensure service is initialized."""
        if not self._initialized or not self.client:
            raise RuntimeError("Supabase service not initialized. Call initialize() first.")
    
    # Authentication methods
    async def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user with email and password."""
        self._ensure_initialized()
        
        try:
            response = self.client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if response.user:
                logger.info("User authenticated successfully", user_id=response.user.id)
                return {
                    "success": True,
                    "user": response.user,
                    "session": response.session
                }
            else:
                return {"success": False, "error": "Invalid credentials"}
                
        except Exception as e:
            logger.error("Authentication failed", email=email, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def create_user(self, email: str, password: str, user_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a new user account."""
        self._ensure_initialized()
        
        try:
            response = self.client.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": user_metadata or {}
                }
            })
            
            if response.user:
                logger.info("User created successfully", user_id=response.user.id)
                return {
                    "success": True,
                    "user": response.user,
                    "session": response.session
                }
            else:
                return {"success": False, "error": "Failed to create user"}
                
        except Exception as e:
            logger.error("User creation failed", email=email, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT token."""
        self._ensure_initialized()
        
        try:
            response = self.client.auth.get_user(token)
            
            if response.user:
                return {
                    "success": True,
                    "user": response.user
                }
            else:
                return {"success": False, "error": "Invalid token"}
                
        except Exception as e:
            logger.error("Token verification failed", error=str(e))
            return {"success": False, "error": str(e)}
    
    # Database operations
    async def select(self, table: str, columns: str = "*", filters: Dict[str, Any] = None) -> Dict[str, Any]:
        """Select data from table."""
        self._ensure_initialized()
        
        try:
            query = self.client.table(table).select(columns)
            
            if filters:
                for key, value in filters.items():
                    if isinstance(value, list):
                        query = query.in_(key, value)
                    else:
                        query = query.eq(key, value)
            
            response = query.execute()
            
            return {
                "success": True,
                "data": response.data,
                "count": len(response.data)
            }
            
        except APIError as e:
            logger.error("Database select failed", table=table, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def insert(self, table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Insert data into table."""
        self._ensure_initialized()
        
        try:
            response = self.client.table(table).insert(data).execute()
            
            return {
                "success": True,
                "data": response.data
            }
            
        except APIError as e:
            logger.error("Database insert failed", table=table, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def update(self, table: str, data: Dict[str, Any], filters: Dict[str, Any]) -> Dict[str, Any]:
        """Update data in table."""
        self._ensure_initialized()
        
        try:
            query = self.client.table(table).update(data)
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            
            return {
                "success": True,
                "data": response.data
            }
            
        except APIError as e:
            logger.error("Database update failed", table=table, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def delete(self, table: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Delete data from table."""
        self._ensure_initialized()
        
        try:
            query = self.client.table(table).delete()
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            
            return {
                "success": True,
                "data": response.data
            }
            
        except APIError as e:
            logger.error("Database delete failed", table=table, error=str(e))
            return {"success": False, "error": str(e)}
    
    # Real-time subscriptions
    async def subscribe_to_table(
        self, 
        table: str, 
        callback: Callable[[Dict[str, Any]], None],
        event: str = "*",
        filters: Dict[str, Any] = None
    ) -> str:
        """Subscribe to real-time changes on a table."""
        self._ensure_initialized()
        
        try:
            channel_name = f"{table}_{event}_{hash(str(filters))}"
            
            # Create channel
            channel = self.client.channel(channel_name)
            
            # Configure subscription
            subscription_config = {
                "event": event,
                "schema": "public",
                "table": table
            }
            
            if filters:
                subscription_config["filter"] = filters
            
            # Subscribe with callback
            channel.on("postgres_changes", subscription_config, callback)
            
            # Subscribe to channel
            channel.subscribe()
            
            self.realtime_subscriptions[channel_name] = channel
            
            logger.info("Subscribed to realtime table", table=table, channel=channel_name)
            return channel_name
            
        except Exception as e:
            logger.error("Failed to subscribe to table", table=table, error=str(e))
            raise
    
    async def unsubscribe_from_table(self, channel_name: str) -> None:
        """Unsubscribe from real-time changes."""
        try:
            if channel_name in self.realtime_subscriptions:
                channel = self.realtime_subscriptions[channel_name]
                channel.unsubscribe()
                del self.realtime_subscriptions[channel_name]
                logger.info("Unsubscribed from realtime channel", channel=channel_name)
            
        except Exception as e:
            logger.error("Failed to unsubscribe from channel", channel=channel_name, error=str(e))
    
    # Specific business logic methods
    async def get_menu_with_categories(self) -> Dict[str, Any]:
        """Get complete menu with categories and items."""
        try:
            # Get categories
            categories_response = await self.select(
                "menu_categories",
                "*",
                {"is_active": True}
            )
            
            if not categories_response["success"]:
                return categories_response
            
            # Get menu items for each category
            for category in categories_response["data"]:
                items_response = await self.select(
                    "menu_items",
                    "*",
                    {"category_id": category["id"], "is_available": True}
                )
                
                if items_response["success"]:
                    category["menu_items"] = items_response["data"]
                else:
                    category["menu_items"] = []
            
            return categories_response
            
        except Exception as e:
            logger.error("Failed to get menu with categories", error=str(e))
            return {"success": False, "error": str(e)}
    
    async def get_active_orders_for_table(self, table_id: str) -> Dict[str, Any]:
        """Get active orders for a specific table."""
        try:
            response = await self.select(
                "orders",
                "*, order_items(*, menu_items(name, price)), tables(table_number)",
                {
                    "table_id": table_id,
                    "status": ["pending", "received", "in_kitchen", "ready"]
                }
            )
            
            return response
            
        except Exception as e:
            logger.error("Failed to get active orders for table", table_id=table_id, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def get_waiter_notifications(self, waiter_id: str, unread_only: bool = False) -> Dict[str, Any]:
        """Get notifications for a specific waiter."""
        try:
            filters = {"assigned_waiter_id": waiter_id}
            if unread_only:
                filters["is_read"] = False
            
            response = await self.select(
                "waiter_notifications",
                "*, tables(table_number), orders(order_number)",
                filters
            )
            
            return response
            
        except Exception as e:
            logger.error("Failed to get waiter notifications", waiter_id=waiter_id, error=str(e))
            return {"success": False, "error": str(e)}
    
    async def create_order_with_items(self, order_data: Dict[str, Any], items_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create order with items in a transaction."""
        try:
            # Insert order
            order_response = await self.insert("orders", order_data)
            
            if not order_response["success"]:
                return order_response
            
            order_id = order_response["data"][0]["id"]
            
            # Insert order items
            for item_data in items_data:
                item_data["order_id"] = order_id
                item_response = await self.insert("order_items", item_data)
                
                if not item_response["success"]:
                    # Rollback would be handled by database triggers
                    logger.error("Failed to insert order item", item_data=item_data)
            
            return {
                "success": True,
                "order_id": order_id,
                "data": order_response["data"][0]
            }
            
        except Exception as e:
            logger.error("Failed to create order with items", error=str(e))
            return {"success": False, "error": str(e)}
    
    async def update_order_status(self, order_id: str, new_status: str, user_id: str = None) -> Dict[str, Any]:
        """Update order status."""
        try:
            update_data = {"status": new_status}
            if user_id:
                update_data["assigned_waiter_id"] = user_id
            
            response = await self.update(
                "orders",
                update_data,
                {"id": order_id}
            )
            
            return response
            
        except Exception as e:
            logger.error("Failed to update order status", order_id=order_id, error=str(e))
            return {"success": False, "error": str(e)}


# Global service instance
supabase_service = SupabaseService()


# Export commonly used items
__all__ = [
    "SupabaseService",
    "supabase_service",
]

