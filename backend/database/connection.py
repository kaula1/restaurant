"""
Database connection and session management.
"""

import asyncio
from typing import AsyncGenerator, Optional
from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import structlog

from config import settings

logger = structlog.get_logger()

# Async engine for async operations
async_engine: Optional[create_async_engine] = None
AsyncSessionLocal: Optional[async_sessionmaker] = None

# Sync engine for sync operations (if needed)
sync_engine: Optional[create_engine] = None
SessionLocal: Optional[sessionmaker] = None


async def init_db() -> None:
    """Initialize database connections."""
    global async_engine, AsyncSessionLocal, sync_engine, SessionLocal
    
    try:
        # Create async engine
        async_database_url = settings.database_url.replace(
            "postgresql://", "postgresql+asyncpg://"
        ).replace("postgres://", "postgresql+asyncpg://")
        
        async_engine = create_async_engine(
            async_database_url,
            echo=settings.database_echo,
            pool_pre_ping=True,
            pool_recycle=300,
            pool_size=10,
            max_overflow=20,
        )
        
        # Create async session factory
        AsyncSessionLocal = async_sessionmaker(
            bind=async_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=True,
            autocommit=False,
        )
        
        # Create sync engine for migrations and admin tasks
        sync_engine = create_engine(
            settings.database_url_sync,
            echo=settings.database_echo,
            pool_pre_ping=True,
            pool_recycle=300,
            pool_size=5,
            max_overflow=10,
        )
        
        # Create sync session factory
        SessionLocal = sessionmaker(
            bind=sync_engine,
            autoflush=True,
            autocommit=False,
        )
        
        # Test the connection
        async with AsyncSessionLocal() as session:
            await session.execute("SELECT 1")
            logger.info("Database connection established successfully")
            
    except Exception as e:
        logger.error("Failed to initialize database", error=str(e))
        raise


async def close_db() -> None:
    """Close database connections."""
    global async_engine, sync_engine
    
    try:
        if async_engine:
            await async_engine.dispose()
            logger.info("Async database engine disposed")
            
        if sync_engine:
            sync_engine.dispose()
            logger.info("Sync database engine disposed")
            
    except Exception as e:
        logger.error("Error closing database connections", error=str(e))


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """Get async database session."""
    if not AsyncSessionLocal:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error("Database session error", error=str(e))
            raise
        finally:
            await session.close()


def get_sync_session() -> Session:
    """Get sync database session."""
    if not SessionLocal:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    
    return SessionLocal()


class DatabaseManager:
    """Database manager for handling connections and transactions."""
    
    def __init__(self):
        self.async_engine = async_engine
        self.sync_engine = sync_engine
    
    async def execute_async(self, query: str, params: dict = None):
        """Execute async query."""
        async with AsyncSessionLocal() as session:
            try:
                result = await session.execute(query, params or {})
                await session.commit()
                return result
            except Exception as e:
                await session.rollback()
                logger.error("Async query execution failed", query=query, error=str(e))
                raise
    
    def execute_sync(self, query: str, params: dict = None):
        """Execute sync query."""
        with SessionLocal() as session:
            try:
                result = session.execute(query, params or {})
                session.commit()
                return result
            except Exception as e:
                session.rollback()
                logger.error("Sync query execution failed", query=query, error=str(e))
                raise
    
    async def health_check(self) -> bool:
        """Check database health."""
        try:
            async with AsyncSessionLocal() as session:
                await session.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False


# Global database manager instance
db_manager = DatabaseManager()


# Event listeners for connection management
@event.listens_for(sync_engine, "connect", once=True)
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas for better performance (if using SQLite)."""
    if "sqlite" in settings.database_url:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA cache_size=1000")
        cursor.execute("PRAGMA temp_store=MEMORY")
        cursor.close()


@event.listens_for(sync_engine, "checkout")
def ping_connection(dbapi_connection, connection_record, connection_proxy):
    """Ping connection on checkout to ensure it's alive."""
    try:
        # Ping the connection
        dbapi_connection.ping(reconnect=True)
    except Exception:
        # Connection is dead, invalidate it
        connection_proxy._pool.invalidate(dbapi_connection)
        raise


# Dependency for FastAPI
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for getting database session."""
    async for session in get_async_session():
        yield session


# Transaction decorator
def transactional(func):
    """Decorator for handling database transactions."""
    async def wrapper(*args, **kwargs):
        async with AsyncSessionLocal() as session:
            try:
                # Add session to kwargs if not present
                if 'session' not in kwargs:
                    kwargs['session'] = session
                
                result = await func(*args, **kwargs)
                await session.commit()
                return result
            except Exception as e:
                await session.rollback()
                logger.error("Transaction failed", function=func.__name__, error=str(e))
                raise
    
    return wrapper


# Connection pool monitoring
async def monitor_connection_pool():
    """Monitor database connection pool status."""
    while True:
        try:
            if async_engine:
                pool = async_engine.pool
                logger.info(
                    "Connection pool status",
                    size=pool.size(),
                    checked_in=pool.checkedin(),
                    checked_out=pool.checkedout(),
                    overflow=pool.overflow(),
                    invalid=pool.invalid()
                )
        except Exception as e:
            logger.error("Error monitoring connection pool", error=str(e))
        
        await asyncio.sleep(60)  # Monitor every minute


# Export commonly used items
__all__ = [
    "init_db",
    "close_db",
    "get_async_session",
    "get_sync_session",
    "get_db",
    "DatabaseManager",
    "db_manager",
    "transactional",
    "async_engine",
    "sync_engine",
    "AsyncSessionLocal",
    "SessionLocal",
]

