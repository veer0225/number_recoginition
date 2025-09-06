"""
ANPR System - Standalone FastAPI Application
This version works without external dependencies like PostgreSQL and Redis
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn
import os
from pathlib import Path

from app.core.config_standalone import standalone_settings
from app.core.database_standalone import engine, Base, init_db
from app.api.api_v1.api_standalone import api_router
from app.core.logging import setup_logging

# Setup logging
setup_logging()

# Initialize database tables
init_db()

# Initialize FastAPI app
app = FastAPI(
    title=standalone_settings.PROJECT_NAME,
    version=standalone_settings.VERSION,
    description="Automatic Number Plate Recognition System API (Standalone)",
    openapi_url=f"{standalone_settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=standalone_settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=standalone_settings.ALLOWED_HOSTS
)

# Include API router
app.include_router(api_router, prefix=standalone_settings.API_V1_STR)

# Mount static files
if os.path.exists(standalone_settings.UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=standalone_settings.UPLOAD_DIR), name="uploads")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "ANPR System API (Standalone)",
        "version": standalone_settings.VERSION,
        "docs": "/docs",
        "health": "/health",
        "database": "SQLite",
        "cache": "In-memory"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": standalone_settings.VERSION,
        "environment": standalone_settings.ENVIRONMENT,
        "database": "SQLite",
        "cache": "In-memory"
    }

@app.get("/favicon.ico")
async def favicon():
    """Favicon endpoint"""
    return FileResponse("static/favicon.ico")

if __name__ == "__main__":
    print("Starting ANPR System in Standalone Mode...")
    print("Database: SQLite")
    print("Cache: In-memory")
    print("No external dependencies required!")
    
    uvicorn.run(
        "app.main_standalone:app",
        host="0.0.0.0",
        port=8000,
        reload=True if standalone_settings.ENVIRONMENT == "development" else False,
        log_level="info"
    )
