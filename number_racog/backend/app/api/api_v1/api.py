"""
Main API router for v1 endpoints
"""

from fastapi import APIRouter
from app.api.api_v1.endpoints import upload, plates, analytics, auth, jobs

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(plates.router, prefix="/plates", tags=["plates"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
