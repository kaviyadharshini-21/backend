"""
Database dependency injection for FastAPI
"""

import asyncio
from database.db_manager import EmailDatabaseManager
from utils.logger import get_logger

logger = get_logger(__name__)


async def init_database():
    """Initialize database on startup"""
    try:
        db_manager = EmailDatabaseManager()
        # The database is automatically initialized in the constructor
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


def get_db_manager() -> EmailDatabaseManager:
    """Get database manager instance"""
    return EmailDatabaseManager()


async def get_db_manager_async() -> EmailDatabaseManager:
    """Get database manager instance for async operations"""
    return EmailDatabaseManager()


def get_email_database() -> EmailDatabaseManager:
    """Get email database manager"""
    return EmailDatabaseManager()


def get_calendar_database() -> EmailDatabaseManager:
    """Get calendar database manager (using email database for now)"""
    return EmailDatabaseManager()


def get_analytics_database() -> EmailDatabaseManager:
    """Get analytics database manager"""
    return EmailDatabaseManager()


def get_user_preferences_database() -> EmailDatabaseManager:
    """Get user preferences database manager"""
    return EmailDatabaseManager()


def get_learning_database() -> EmailDatabaseManager:
    """Get learning database manager"""
    return EmailDatabaseManager()


async def check_database_health() -> bool:
    """Check database health and connectivity"""
    try:
        db_manager = EmailDatabaseManager()
        # Perform a simple database operation to check connectivity
        # This is a placeholder - implement based on your database structure
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


async def get_database_stats() -> dict:
    """Get database statistics"""
    try:
        db_manager = EmailDatabaseManager()
        # This would return actual database statistics
        # For now, return placeholder data
        return {
            "total_emails": 0,
            "total_events": 0,
            "total_feedback": 0,
            "database_size": "0 MB",
            "last_backup": None,
            "connection_status": "healthy"
        }
    except Exception as e:
        logger.error(f"Failed to get database stats: {e}")
        return {
            "error": str(e),
            "connection_status": "error"
        }
