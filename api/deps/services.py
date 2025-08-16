"""
Service dependency injection for FastAPI
"""

from typing import Generator
from services.enhanced_email_processor import EnhancedEmailProcessor
from services.calendar_service import GoogleCalendarManager
from services.scheduler_service import SmartScheduler
from services.ai_service import AICalendarAssistant
from services.learning_service import LearningEngine
from database.db_manager import EmailDatabaseManager
from utils.logger import get_logger

logger = get_logger(__name__)


def get_email_processor() -> EnhancedEmailProcessor:
    """Get enhanced email processor instance"""
    return EnhancedEmailProcessor(enable_learning=True)


def get_calendar_manager() -> GoogleCalendarManager:
    """Get Google Calendar manager instance"""
    return GoogleCalendarManager()


def get_scheduler() -> SmartScheduler:
    """Get smart scheduler instance"""
    calendar_manager = get_calendar_manager()
    return SmartScheduler(calendar_manager)


def get_ai_assistant() -> AICalendarAssistant:
    """Get AI calendar assistant instance"""
    calendar_manager = get_calendar_manager()
    scheduler = get_scheduler()
    return AICalendarAssistant(calendar_manager, scheduler)


def get_learning_engine() -> LearningEngine:
    """Get learning engine instance"""
    return LearningEngine()


def get_db_manager() -> EmailDatabaseManager:
    """Get database manager instance"""
    return EmailDatabaseManager()


# Additional service dependencies for specific use cases
def get_email_classifier() -> EnhancedEmailProcessor:
    """Get email processor for classification only"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    return processor


def get_thread_analyzer() -> EnhancedEmailProcessor:
    """Get email processor for thread analysis"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    return processor


def get_draft_generator() -> EnhancedEmailProcessor:
    """Get email processor for draft generation"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    return processor


def get_smart_scheduler() -> SmartScheduler:
    """Get smart scheduler with enhanced features"""
    calendar_manager = get_calendar_manager()
    return SmartScheduler(calendar_manager)


def get_ai_calendar_service() -> AICalendarAssistant:
    """Get AI calendar service with enhanced capabilities"""
    calendar_manager = get_calendar_manager()
    scheduler = get_scheduler()
    return AICalendarAssistant(calendar_manager, scheduler)


def get_enhanced_learning_engine() -> LearningEngine:
    """Get enhanced learning engine with advanced features"""
    return LearningEngine()


def get_email_database() -> EmailDatabaseManager:
    """Get email database manager for data operations"""
    return EmailDatabaseManager()


def get_calendar_database() -> EmailDatabaseManager:
    """Get calendar database manager (using email database for now)"""
    return EmailDatabaseManager()


def get_analytics_processor() -> EnhancedEmailProcessor:
    """Get email processor for analytics purposes"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    return processor


def get_feedback_processor() -> LearningEngine:
    """Get learning engine for feedback processing"""
    return LearningEngine()


def get_user_preferences_manager() -> EmailDatabaseManager:
    """Get database manager for user preferences"""
    return EmailDatabaseManager()


def get_performance_monitor() -> EnhancedEmailProcessor:
    """Get email processor for performance monitoring"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    return processor


def get_batch_processor() -> EnhancedEmailProcessor:
    """Get email processor optimized for batch processing"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    processor.parallel_processing = True
    processor.max_workers = 8
    return processor


def get_realtime_processor() -> EnhancedEmailProcessor:
    """Get email processor optimized for real-time processing"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    processor.parallel_processing = False  # Sequential for real-time
    return processor


def get_ai_enhanced_calendar() -> AICalendarAssistant:
    """Get AI calendar assistant with enhanced AI capabilities"""
    calendar_manager = get_calendar_manager()
    scheduler = get_scheduler()
    ai_assistant = AICalendarAssistant(calendar_manager, scheduler)
    return ai_assistant


def get_comprehensive_processor() -> EnhancedEmailProcessor:
    """Get comprehensive email processor with all features enabled"""
    processor = EnhancedEmailProcessor(enable_learning=True)
    processor.parallel_processing = True
    processor.max_workers = 6
    return processor
