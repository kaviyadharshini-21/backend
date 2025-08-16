"""
Main entry point for the FastAPI application.
This file serves as the entry point for running the FastAPI server.
"""

import uvicorn
from app.main import app

if __name__ == "__main__":
    """
    Run the FastAPI application using uvicorn.
    
    This starts the server on localhost:8000 with auto-reload enabled for development.
    """
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )



