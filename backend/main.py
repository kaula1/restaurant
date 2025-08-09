"""
Main FastAPI application for Restaurant Table Ordering System.
"""

import logging
import sys
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from config import settings
from database.connection import init_db, close_db
from routers import (
    auth,
    tables,
    menu,
    orders,
    notifications,
    users,
    health,
    admin
)
from services.firebase_service import FirebaseService
from services.supabase_service import SupabaseService
from middleware.auth import AuthMiddleware
from middleware.rate_limit import RateLimitMiddleware
from middleware.logging import LoggingMiddleware
from utils.exceptions import (
    CustomHTTPException,
    ValidationException,
    DatabaseException,
    AuthenticationException,
    AuthorizationException
)


# Configure structured logging
def configure_logging():
    """Configure structured logging for the application."""
    log_level = getattr(logging, settings.log_level.upper())
    
    if settings.log_format == "json":
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.UnicodeDecoder(),
                structlog.processors.JSONRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    else:
        # Console logging for development
        structlog.configure(
            processors=[
                structlog.stdlib.filter_by_level,
                structlog.stdlib.add_logger_name,
                structlog.stdlib.add_log_level,
                structlog.stdlib.PositionalArgumentsFormatter(),
                structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S"),
                structlog.dev.ConsoleRenderer()
            ],
            context_class=dict,
            logger_factory=structlog.stdlib.LoggerFactory(),
            wrapper_class=structlog.stdlib.BoundLogger,
            cache_logger_on_first_use=True,
        )
    
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager."""
    logger = structlog.get_logger()
    
    try:
        # Startup
        logger.info("Starting Restaurant Table Ordering System API", version=settings.app_version)
        
        # Initialize database
        await init_db()
        logger.info("Database initialized successfully")
        
        # Initialize Firebase
        firebase_service = FirebaseService()
        await firebase_service.initialize()
        logger.info("Firebase service initialized")
        
        # Initialize Supabase
        supabase_service = SupabaseService()
        await supabase_service.initialize()
        logger.info("Supabase service initialized")
        
        logger.info("Application startup completed successfully")
        
        yield
        
    except Exception as e:
        logger.error("Failed to start application", error=str(e))
        raise
    finally:
        # Shutdown
        logger.info("Shutting down application")
        
        # Close database connections
        await close_db()
        logger.info("Database connections closed")
        
        # Cleanup Firebase
        if 'firebase_service' in locals():
            await firebase_service.cleanup()
            logger.info("Firebase service cleaned up")
        
        # Cleanup Supabase
        if 'supabase_service' in locals():
            await supabase_service.cleanup()
            logger.info("Supabase service cleaned up")
        
        logger.info("Application shutdown completed")


# Configure logging before creating the app
configure_logging()

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="A complete restaurant table ordering system with real-time synchronization",
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
    lifespan=lifespan
)

# Add middleware
if not settings.is_production:
    # Trust all hosts in development
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])
else:
    # Restrict hosts in production
    app.add_middleware(
        TrustedHostMiddleware, 
        allowed_hosts=["localhost", "127.0.0.1", "*.railway.app", "*.render.com"]
    )

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthMiddleware)


# Exception handlers
@app.exception_handler(CustomHTTPException)
async def custom_http_exception_handler(request: Request, exc: CustomHTTPException):
    """Handle custom HTTP exceptions."""
    logger = structlog.get_logger()
    logger.error(
        "Custom HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
        method=request.method
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "type": exc.__class__.__name__,
            "timestamp": structlog.processors.TimeStamper(fmt="iso")._stamper(),
        }
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions."""
    logger = structlog.get_logger()
    logger.error(
        "HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
        method=request.method
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "message": exc.detail,
            "type": "HTTPException",
            "timestamp": structlog.processors.TimeStamper(fmt="iso")._stamper(),
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors."""
    logger = structlog.get_logger()
    logger.error(
        "Validation error",
        errors=exc.errors(),
        path=request.url.path,
        method=request.method
    )
    
    return JSONResponse(
        status_code=422,
        content={
            "error": True,
            "message": "Validation error",
            "type": "ValidationError",
            "details": exc.errors(),
            "timestamp": structlog.processors.TimeStamper(fmt="iso")._stamper(),
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions."""
    logger = structlog.get_logger()
    logger.error(
        "Unhandled exception",
        error=str(exc),
        type=exc.__class__.__name__,
        path=request.url.path,
        method=request.method,
        exc_info=True
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "message": "Internal server error" if settings.is_production else str(exc),
            "type": "InternalServerError",
            "timestamp": structlog.processors.TimeStamper(fmt="iso")._stamper(),
        }
    )


# Include routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(tables.router, prefix="/api/v1/tables", tags=["Tables"])
app.include_router(menu.router, prefix="/api/v1/menu", tags=["Menu"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["Orders"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["Notifications"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "environment": settings.environment,
        "docs_url": "/docs" if settings.debug else None,
        "health_check": "/health",
        "api_prefix": "/api/v1"
    }


@app.get("/api/v1")
async def api_info():
    """API information endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "endpoints": {
            "authentication": "/api/v1/auth",
            "tables": "/api/v1/tables",
            "menu": "/api/v1/menu",
            "orders": "/api/v1/orders",
            "notifications": "/api/v1/notifications",
            "users": "/api/v1/users",
            "admin": "/api/v1/admin"
        }
    }


if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload and settings.is_development,
        log_level=settings.log_level.lower(),
        access_log=True,
        use_colors=not settings.is_production,
    )

