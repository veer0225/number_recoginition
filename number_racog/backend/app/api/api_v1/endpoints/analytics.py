"""
Analytics endpoints for processing statistics and insights
"""

from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from loguru import logger

from app.core.database import get_db
from app.models.plate import Plate
from app.models.processing_job import ProcessingJob
from app.services.analytics_service import AnalyticsService

router = APIRouter()
analytics_service = AnalyticsService()


@router.get("/dashboard")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Get dashboard statistics and overview
    """
    try:
        stats = analytics_service.get_dashboard_stats(db)
        return stats
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/processing-stats")
async def get_processing_stats(
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get processing statistics for the last N days
    """
    try:
        stats = analytics_service.get_processing_stats(db, days)
        return stats
        
    except Exception as e:
        logger.error(f"Error getting processing stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/accuracy-metrics")
async def get_accuracy_metrics(db: Session = Depends(get_db)):
    """
    Get accuracy metrics and model performance
    """
    try:
        metrics = analytics_service.get_accuracy_metrics(db)
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting accuracy metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/top-plates")
async def get_top_plates(
    limit: int = Query(10, ge=1, le=100),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get most frequently detected license plates
    """
    try:
        top_plates = analytics_service.get_top_plates(db, limit, days)
        return top_plates
        
    except Exception as e:
        logger.error(f"Error getting top plates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/source-breakdown")
async def get_source_breakdown(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get breakdown of detections by source type
    """
    try:
        breakdown = analytics_service.get_source_breakdown(db, days)
        return breakdown
        
    except Exception as e:
        logger.error(f"Error getting source breakdown: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/confidence-distribution")
async def get_confidence_distribution(db: Session = Depends(get_db)):
    """
    Get distribution of confidence scores
    """
    try:
        distribution = analytics_service.get_confidence_distribution(db)
        return distribution
        
    except Exception as e:
        logger.error(f"Error getting confidence distribution: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/hourly-activity")
async def get_hourly_activity(
    date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get hourly activity for a specific date or today
    """
    try:
        activity = analytics_service.get_hourly_activity(db, date)
        return activity
        
    except Exception as e:
        logger.error(f"Error getting hourly activity: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance-trends")
async def get_performance_trends(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get performance trends over time
    """
    try:
        trends = analytics_service.get_performance_trends(db, days)
        return trends
        
    except Exception as e:
        logger.error(f"Error getting performance trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/error-analysis")
async def get_error_analysis(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """
    Get error analysis and failure patterns
    """
    try:
        analysis = analytics_service.get_error_analysis(db, days)
        return analysis
        
    except Exception as e:
        logger.error(f"Error getting error analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
