"""
Firebase service for push notifications and cloud messaging.
"""

import asyncio
import json
from typing import Dict, List, Optional, Any
import structlog
import firebase_admin
from firebase_admin import credentials, messaging
from firebase_admin.exceptions import FirebaseError

from config import settings

logger = structlog.get_logger()


class FirebaseService:
    """Service for Firebase Cloud Messaging and push notifications."""
    
    def __init__(self):
        self.app: Optional[firebase_admin.App] = None
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize Firebase Admin SDK."""
        try:
            # Initialize Firebase Admin SDK
            if settings.firebase_credentials_path:
                # Use service account key file
                cred = credentials.Certificate(settings.firebase_credentials_path)
            else:
                # Use default credentials (for cloud deployment)
                cred = credentials.ApplicationDefault()
            
            self.app = firebase_admin.initialize_app(cred, {
                'projectId': settings.firebase_project_id,
                'storageBucket': settings.firebase_storage_bucket
            })
            
            self._initialized = True
            logger.info("Firebase service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Firebase service", error=str(e))
            raise
    
    async def cleanup(self) -> None:
        """Cleanup Firebase connections."""
        try:
            if self.app:
                firebase_admin.delete_app(self.app)
                self._initialized = False
                logger.info("Firebase service cleaned up")
                
        except Exception as e:
            logger.error("Error cleaning up Firebase service", error=str(e))
    
    def _ensure_initialized(self) -> None:
        """Ensure service is initialized."""
        if not self._initialized or not self.app:
            raise RuntimeError("Firebase service not initialized. Call initialize() first.")
    
    async def send_notification(
        self,
        token: str,
        title: str,
        body: str,
        data: Dict[str, str] = None,
        android_config: Dict[str, Any] = None,
        ios_config: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Send push notification to a single device."""
        self._ensure_initialized()
        
        try:
            # Create message
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                token=token,
                android=messaging.AndroidConfig(**android_config) if android_config else None,
                apns=messaging.APNSConfig(**ios_config) if ios_config else None
            )
            
            # Send message
            response = messaging.send(message)
            
            logger.info("Push notification sent successfully", 
                       token=token[:20] + "...", 
                       message_id=response)
            
            return {
                "success": True,
                "message_id": response
            }
            
        except FirebaseError as e:
            logger.error("Failed to send push notification", 
                        token=token[:20] + "...", 
                        error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def send_multicast_notification(
        self,
        tokens: List[str],
        title: str,
        body: str,
        data: Dict[str, str] = None,
        android_config: Dict[str, Any] = None,
        ios_config: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Send push notification to multiple devices."""
        self._ensure_initialized()
        
        try:
            # Create multicast message
            message = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                tokens=tokens,
                android=messaging.AndroidConfig(**android_config) if android_config else None,
                apns=messaging.APNSConfig(**ios_config) if ios_config else None
            )
            
            # Send message
            response = messaging.send_multicast(message)
            
            logger.info("Multicast push notification sent", 
                       token_count=len(tokens),
                       success_count=response.success_count,
                       failure_count=response.failure_count)
            
            return {
                "success": True,
                "success_count": response.success_count,
                "failure_count": response.failure_count,
                "responses": response.responses
            }
            
        except FirebaseError as e:
            logger.error("Failed to send multicast push notification", 
                        token_count=len(tokens), 
                        error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def send_topic_notification(
        self,
        topic: str,
        title: str,
        body: str,
        data: Dict[str, str] = None,
        android_config: Dict[str, Any] = None,
        ios_config: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Send push notification to a topic."""
        self._ensure_initialized()
        
        try:
            # Create message
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                topic=topic,
                android=messaging.AndroidConfig(**android_config) if android_config else None,
                apns=messaging.APNSConfig(**ios_config) if ios_config else None
            )
            
            # Send message
            response = messaging.send(message)
            
            logger.info("Topic push notification sent successfully", 
                       topic=topic, 
                       message_id=response)
            
            return {
                "success": True,
                "message_id": response
            }
            
        except FirebaseError as e:
            logger.error("Failed to send topic push notification", 
                        topic=topic, 
                        error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def subscribe_to_topic(self, tokens: List[str], topic: str) -> Dict[str, Any]:
        """Subscribe tokens to a topic."""
        self._ensure_initialized()
        
        try:
            response = messaging.subscribe_to_topic(tokens, topic)
            
            logger.info("Subscribed tokens to topic", 
                       topic=topic,
                       token_count=len(tokens),
                       success_count=response.success_count,
                       failure_count=response.failure_count)
            
            return {
                "success": True,
                "success_count": response.success_count,
                "failure_count": response.failure_count
            }
            
        except FirebaseError as e:
            logger.error("Failed to subscribe tokens to topic", 
                        topic=topic, 
                        error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def unsubscribe_from_topic(self, tokens: List[str], topic: str) -> Dict[str, Any]:
        """Unsubscribe tokens from a topic."""
        self._ensure_initialized()
        
        try:
            response = messaging.unsubscribe_from_topic(tokens, topic)
            
            logger.info("Unsubscribed tokens from topic", 
                       topic=topic,
                       token_count=len(tokens),
                       success_count=response.success_count,
                       failure_count=response.failure_count)
            
            return {
                "success": True,
                "success_count": response.success_count,
                "failure_count": response.failure_count
            }
            
        except FirebaseError as e:
            logger.error("Failed to unsubscribe tokens from topic", 
                        topic=topic, 
                        error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    # Restaurant-specific notification methods
    async def notify_waiters_new_order(
        self,
        waiter_tokens: List[str],
        table_number: int,
        order_number: str,
        order_id: str
    ) -> Dict[str, Any]:
        """Send new order notification to waiters."""
        return await self.send_multicast_notification(
            tokens=waiter_tokens,
            title=f"New Order - Table {table_number}",
            body=f"Order {order_number} has been placed",
            data={
                "type": "order_placed",
                "table_number": str(table_number),
                "order_id": order_id,
                "order_number": order_number,
                "action": "view_order"
            },
            android_config={
                "priority": "high",
                "notification": {
                    "sound": "default",
                    "click_action": "FLUTTER_NOTIFICATION_CLICK",
                    "channel_id": "orders"
                }
            },
            ios_config={
                "aps": {
                    "alert": {
                        "title": f"New Order - Table {table_number}",
                        "body": f"Order {order_number} has been placed"
                    },
                    "sound": "default",
                    "badge": 1
                }
            }
        )
    
    async def notify_waiter_call(
        self,
        waiter_tokens: List[str],
        table_number: int,
        message: str = None
    ) -> Dict[str, Any]:
        """Send waiter call notification."""
        body = message or f"Table {table_number} needs assistance"
        
        return await self.send_multicast_notification(
            tokens=waiter_tokens,
            title=f"Waiter Call - Table {table_number}",
            body=body,
            data={
                "type": "waiter_called",
                "table_number": str(table_number),
                "action": "go_to_table",
                "urgent": "true"
            },
            android_config={
                "priority": "high",
                "notification": {
                    "sound": "default",
                    "click_action": "FLUTTER_NOTIFICATION_CLICK",
                    "channel_id": "urgent",
                    "color": "#FF0000"
                }
            },
            ios_config={
                "aps": {
                    "alert": {
                        "title": f"Waiter Call - Table {table_number}",
                        "body": body
                    },
                    "sound": "default",
                    "badge": 1,
                    "category": "URGENT"
                }
            }
        )
    
    async def notify_bill_request(
        self,
        waiter_tokens: List[str],
        table_number: int
    ) -> Dict[str, Any]:
        """Send bill request notification."""
        return await self.send_multicast_notification(
            tokens=waiter_tokens,
            title=f"Bill Request - Table {table_number}",
            body=f"Table {table_number} has requested the bill",
            data={
                "type": "bill_requested",
                "table_number": str(table_number),
                "action": "prepare_bill",
                "urgent": "true"
            },
            android_config={
                "priority": "high",
                "notification": {
                    "sound": "default",
                    "click_action": "FLUTTER_NOTIFICATION_CLICK",
                    "channel_id": "bills"
                }
            },
            ios_config={
                "aps": {
                    "alert": {
                        "title": f"Bill Request - Table {table_number}",
                        "body": f"Table {table_number} has requested the bill"
                    },
                    "sound": "default",
                    "badge": 1
                }
            }
        )
    
    async def notify_order_ready(
        self,
        waiter_tokens: List[str],
        table_number: int,
        order_number: str,
        order_id: str
    ) -> Dict[str, Any]:
        """Send order ready notification."""
        return await self.send_multicast_notification(
            tokens=waiter_tokens,
            title=f"Order Ready - Table {table_number}",
            body=f"Order {order_number} is ready for service",
            data={
                "type": "order_ready",
                "table_number": str(table_number),
                "order_id": order_id,
                "order_number": order_number,
                "action": "serve_order",
                "urgent": "true"
            },
            android_config={
                "priority": "high",
                "notification": {
                    "sound": "default",
                    "click_action": "FLUTTER_NOTIFICATION_CLICK",
                    "channel_id": "kitchen",
                    "color": "#00FF00"
                }
            },
            ios_config={
                "aps": {
                    "alert": {
                        "title": f"Order Ready - Table {table_number}",
                        "body": f"Order {order_number} is ready for service"
                    },
                    "sound": "default",
                    "badge": 1,
                    "category": "ORDER_READY"
                }
            }
        )
    
    async def validate_token(self, token: str) -> bool:
        """Validate FCM token."""
        try:
            # Try to send a test message (dry run)
            message = messaging.Message(
                data={"test": "true"},
                token=token
            )
            
            messaging.send(message, dry_run=True)
            return True
            
        except FirebaseError:
            return False


# Global service instance
firebase_service = FirebaseService()


# Export commonly used items
__all__ = [
    "FirebaseService",
    "firebase_service",
]

