"""
FastAPI Main Application Entry Point
Comprehensive Email and Calendar Management Backend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from contextlib import asynccontextmanager

from api.routers.email_router import router as email_router
from api.routers.calendar_router import router as calendar_router
from api.routers.ai_router import router as ai_router
from api.routers.analytics_router import router as analytics_router
from api.routers.health_router import router as health_router
from api.deps.database import init_database
from utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("🚀 Starting Email & Calendar AI Backend...")
    
    # Initialize database
    try:
        await init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Email & Calendar AI Backend...")


# Create FastAPI app with metadata
app = FastAPI(
    title="Email & Calendar AI Processing Backend",
    description="""
    ## Email & Calendar AI Processing System

    A comprehensive backend system for intelligent email processing and calendar management with AI capabilities.

    ### Email Features:
    - **Email Classification**: Multi-dimensional email categorization with confidence scoring
    - **Thread Analysis**: Context extraction and intent analysis
    - **Draft Generation**: Intelligent response generation with personalization
    - **Learning Engine**: Continuous improvement from user feedback
    - **Email Fetching**: IMAP integration for email retrieval
    - **Batch Processing**: Process multiple emails concurrently

    ### Calendar Features:
    - **Google Calendar Integration**: Full CRUD operations for events
    - **Smart Scheduling**: Conflict detection and free time finding
    - **AI-Powered Scheduling**: Natural language command processing
    - **Meeting Summarization**: AI-powered meeting notes analysis
    - **Multi-Calendar Support**: Manage multiple calendars
    - **Timezone Handling**: Automatic timezone conversion

    ### AI Capabilities:
    - **Natural Language Processing**: Parse scheduling commands
    - **Email Intelligence**: Classification, summarization, intent analysis
    - **Personalization**: User preference learning and adaptation
    - **Confidence Scoring**: Explainable AI with reasoning

    ### API Structure:
    - `/api/v1/emails/` - Email processing and management endpoints
    - `/api/v1/calendar/` - Calendar management and scheduling endpoints
    - `/api/v1/ai/` - AI processing and natural language endpoints
    - `/api/v1/analytics/` - Analytics and reporting endpoints
    - `/api/v1/health/` - System health and status endpoints

    ### Key Endpoints:
    - `POST /api/v1/emails/process` - Process single email with AI
    - `POST /api/v1/emails/batch-process` - Process multiple emails
    - `GET /api/v1/emails/fetch` - Fetch emails from IMAP
    - `POST /api/v1/calendar/events` - Create calendar event
    - `GET /api/v1/calendar/events` - List calendar events
    - `POST /api/v1/calendar/free-time` - Find available time slots
    - `POST /api/v1/ai/schedule` - AI-powered scheduling
    - `POST /api/v1/ai/summarize-meeting` - Summarize meeting notes
    """,
    version="1.0.0",
    contact={
        "name": "Email & Calendar AI Team",
        "email": "support@emailcalendarai.com",
    },
    license_info={
        "name": "MIT",
    },
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=["*"]  # Configure based on your needs
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if app.debug else "An unexpected error occurred",
            "type": "internal_error"
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "type": "http_error",
            "status_code": exc.status_code
        }
    )


# Include routers
app.include_router(
    health_router,
    prefix="/api/v1/health",
    tags=["Health & Status"]
)

app.include_router(
    email_router,
    prefix="/api/v1/emails",
    tags=["Email Processing"]
)

app.include_router(
    calendar_router,
    prefix="/api/v1/calendar",
    tags=["Calendar Management"]
)

app.include_router(
    ai_router,
    prefix="/api/v1/ai",
    tags=["AI Processing"]
)

app.include_router(
    analytics_router,
    prefix="/api/v1/analytics",
    tags=["Analytics & Reporting"]
)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Email & Calendar AI Processing Backend",
        "version": "1.0.0",
        "status": "active",
        "docs": "/docs",
        "health": "/api/v1/health/status",
        "endpoints": {
            "emails": "/api/v1/emails/",
            "calendar": "/api/v1/calendar/",
            "ai": "/api/v1/ai/",
            "analytics": "/api/v1/analytics/"
        },
        "features": {
            "email_processing": "AI-powered email classification, summarization, and response generation",
            "calendar_management": "Google Calendar integration with smart scheduling",
            "ai_assistant": "Natural language processing for scheduling and email management",
            "analytics": "Performance metrics and learning insights"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
