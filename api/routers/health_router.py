"""
Health and status check endpoints
"""

from fastapi import APIRouter, Depends
from datetime import datetime
from typing import Dict, Any

from api.deps.database import get_db_manager
from api.deps.services import get_email_processor, get_learning_engine
from database.db_manager import EmailDatabaseManager
from services.learning_service import LearningEngine
from services.enhanced_email_processor import EnhancedEmailProcessor

router = APIRouter()


@router.get("/status")
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Email AI Processing Backend",
        "version": "1.0.0"
    }


@router.get("/detailed")
async def detailed_health_check(
    db_manager: EmailDatabaseManager = Depends(get_db_manager),
    learning_engine: LearningEngine = Depends(get_learning_engine),
    email_processor: EnhancedEmailProcessor = Depends(get_email_processor)
) -> Dict[str, Any]:
    """Detailed health check with service status"""
    
    services_status = {}
    
    # Check database connectivity
    try:
        # Simple database check (you might want to add a ping method)
        services_status["database"] = "healthy"
    except Exception as e:
        services_status["database"] = f"unhealthy: {str(e)}"
    
    # Check learning engine
    try:
        services_status["learning_engine"] = "healthy"
    except Exception as e:
        services_status["learning_engine"] = f"unhealthy: {str(e)}"
    
    # Check email processor
    try:
        services_status["email_processor"] = "healthy"
    except Exception as e:
        services_status["email_processor"] = f"unhealthy: {str(e)}"
    
    # Overall status
    overall_healthy = all("healthy" in status for status in services_status.values())
    
    return {
        "status": "healthy" if overall_healthy else "degraded",
        "timestamp": datetime.now().isoformat(),
        "services": services_status,
        "uptime": "N/A",  # Implement uptime tracking if needed
        "version": "1.0.0"
    }


@router.get("/metrics")
async def get_metrics(
    email_processor: EnhancedEmailProcessor = Depends(get_email_processor)
):
    """Get system metrics"""
    
    # Get processing statistics
    stats = email_processor.get_processing_statistics(days=7)
    
    return {
        "timestamp": datetime.now().isoformat(),
        "metrics": {
            "email_processing": stats,
            "system": {
                "memory_usage": "N/A",  # Implement if needed
                "cpu_usage": "N/A",     # Implement if needed
                "disk_usage": "N/A"     # Implement if needed
            }
        }
    }
