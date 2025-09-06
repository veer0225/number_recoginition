"""
Standalone API router that uses mock AI endpoints
"""

from fastapi import APIRouter

from app.api.api_v1.endpoints import (
    auth,
    plates,
    jobs,
    analytics,
    upload_standalone  # Use standalone upload endpoints
)

api_router = APIRouter()

# Include all endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(plates.router, prefix="/plates", tags=["license-plates"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["processing-jobs"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(upload_standalone.router, prefix="/upload", tags=["upload"])
