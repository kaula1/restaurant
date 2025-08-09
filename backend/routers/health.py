"""
Health check router for monitoring system status.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from database.connection import get_db, db_manager
from services.supabase_service import supabase_service
from services.firebase_service import firebase_service
from config import settings

logger = structlog.get_logger()
router = APIRouter()


@router.get("/")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment
    }


@router.get("/detailed")
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """Detailed health check with service status."""
    health_status = {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "checks": {}
    }
    
    # Database health check
    try:
        db_healthy = await db_manager.health_check()
        health_status["checks"]["database"] = {
            "status": "healthy" if db_healthy else "unhealthy",
            "message": "Database connection successful" if db_healthy else "Database connection failed"
        }
    except Exception as e:
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "message": f"Database error: {str(e)}"
        }
        health_status["status"] = "unhealthy"
    
    # Supabase health check
    try:
        if supabase_service._initialized:
            health_status["checks"]["supabase"] = {
                "status": "healthy",
                "message": "Supabase service initialized"
            }
        else:
            health_status["checks"]["supabase"] = {
                "status": "unhealthy",
                "message": "Supabase service not initialized"
            }
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["checks"]["supabase"] = {
            "status": "unhealthy",
            "message": f"Supabase error: {str(e)}"
        }
        health_status["status"] = "unhealthy"
    
    # Firebase health check
    try:
        if firebase_service._initialized:
            health_status["checks"]["firebase"] = {
                "status": "healthy",
                "message": "Firebase service initialized"
            }
        else:
            health_status["checks"]["firebase"] = {
                "status": "unhealthy",
                "message": "Firebase service not initialized"
            }
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["checks"]["firebase"] = {
            "status": "unhealthy",
            "message": f"Firebase error: {str(e)}"
        }
        health_status["status"] = "unhealthy"
    
    return health_status


@router.get("/ready")
async def readiness_check():
    """Readiness check for Kubernetes/Docker."""
    return {"status": "ready"}


@router.get("/live")
async def liveness_check():
    """Liveness check for Kubernetes/Docker."""
    return {"status": "alive"}

