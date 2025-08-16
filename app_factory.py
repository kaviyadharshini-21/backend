"""
Application factory for initializing the calendar backend services.
"""

from services.calendar_service import GoogleCalendarService
from services.scheduler_service import SmartScheduler
from services.ai_service import AICalendarAssistant
from services.sync_service import CalendarSyncService
from services.timezone_service import TimeZoneService

from controllers.calendar_controller import CalendarController
from controllers.ai_controller import AIController
from controllers.scheduler_controller import SchedulerController

from utils.logger import get_logger

logger = get_logger(__name__)


class CalendarApplication:
    """Main application class that initializes all services and controllers"""
    
    def __init__(self):
        self.calendar_service = None
        self.scheduler_service = None
        self.ai_service = None
        self.sync_service = None
        self.timezone_service = None
        
        self.calendar_controller = None
        self.ai_controller = None
        self.scheduler_controller = None
        
        self.initialized = False
    
    def initialize(self) -> bool:
        """Initialize all services and controllers"""
        try:
            logger.info("Initializing Calendar Application...")
            
            # Initialize core services
            self.calendar_service = GoogleCalendarService()
            
            # Authenticate with Google Calendar
            if not self.calendar_service.authenticate():
                logger.error("Failed to authenticate with Google Calendar")
                return False
            
            # Initialize dependent services
            self.scheduler_service = SmartScheduler(self.calendar_service)
            self.ai_service = AICalendarAssistant(self.calendar_service, self.scheduler_service)
            self.sync_service = CalendarSyncService(self.calendar_service)
            self.timezone_service = TimeZoneService()
            
            # Initialize controllers
            self.calendar_controller = CalendarController(self.calendar_service)
            self.ai_controller = AIController(self.ai_service)
            self.scheduler_controller = SchedulerController(self.scheduler_service)
            
            self.initialized = True
            logger.info("Calendar Application initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize application: {e}")
            return False
    
    def get_calendar_controller(self) -> CalendarController:
        """Get calendar controller instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.calendar_controller
    
    def get_ai_controller(self) -> AIController:
        """Get AI controller instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.ai_controller
    
    def get_scheduler_controller(self) -> SchedulerController:
        """Get scheduler controller instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.scheduler_controller
    
    def get_calendar_service(self) -> GoogleCalendarService:
        """Get calendar service instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.calendar_service
    
    def get_ai_service(self) -> AICalendarAssistant:
        """Get AI service instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.ai_service
    
    def get_scheduler_service(self) -> SmartScheduler:
        """Get scheduler service instance"""
        if not self.initialized:
            raise RuntimeError("Application not initialized")
        return self.scheduler_service


# Global application instance
app = CalendarApplication()


def create_app() -> CalendarApplication:
    """Create and initialize the application"""
    if not app.initialized:
        if not app.initialize():
            raise RuntimeError("Failed to initialize application")
    return app


def get_app() -> CalendarApplication:
    """Get the application instance"""
    return app




