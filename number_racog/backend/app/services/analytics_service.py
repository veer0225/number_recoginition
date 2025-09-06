"""
Analytics service for processing statistics and insights
"""

from typing import Dict, List, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from datetime import datetime, timedelta
from loguru import logger

from app.models.plate import Plate
from app.models.processing_job import ProcessingJob, JobStatus


class AnalyticsService:
    """Service for analytics and reporting"""
    
    def get_dashboard_stats(self, db: Session) -> Dict[str, Any]:
        """Get comprehensive dashboard statistics"""
        try:
            # Basic plate statistics
            total_plates = db.query(Plate).count()
            plates_today = db.query(Plate).filter(
                func.date(Plate.detected_at) == datetime.now().date()
            ).count()
            
            # Processing job statistics
            total_jobs = db.query(ProcessingJob).count()
            active_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status.in_([JobStatus.PENDING, JobStatus.PROCESSING])
            ).count()
            
            # Recent activity
            recent_plates = db.query(Plate).order_by(desc(Plate.detected_at)).limit(5).all()
            recent_jobs = db.query(ProcessingJob).order_by(desc(ProcessingJob.created_at)).limit(5).all()
            
            # Performance metrics
            avg_confidence = db.query(func.avg(Plate.confidence)).scalar() or 0.0
            success_rate = self._calculate_success_rate(db)
            
            return {
                "overview": {
                    "total_plates": total_plates,
                    "plates_today": plates_today,
                    "total_jobs": total_jobs,
                    "active_jobs": active_jobs,
                    "average_confidence": round(float(avg_confidence), 3),
                    "success_rate": round(success_rate, 2)
                },
                "recent_plates": [
                    {
                        "id": plate.id,
                        "plate_number": plate.plate_number,
                        "confidence": plate.confidence,
                        "detected_at": plate.detected_at.isoformat(),
                        "source_type": plate.source_type
                    } for plate in recent_plates
                ],
                "recent_jobs": [
                    {
                        "id": job.id,
                        "name": job.name,
                        "status": job.status,
                        "progress": job.progress_percentage,
                        "created_at": job.created_at.isoformat()
                    } for job in recent_jobs
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            return {}
    
    def get_processing_stats(self, db: Session, days: int = 7) -> Dict[str, Any]:
        """Get processing statistics for the last N days"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Daily processing counts
            daily_stats = db.query(
                func.date(Plate.detected_at).label('date'),
                func.count(Plate.id).label('count'),
                func.avg(Plate.confidence).label('avg_confidence')
            ).filter(
                Plate.detected_at >= start_date
            ).group_by(
                func.date(Plate.detected_at)
            ).order_by('date').all()
            
            # Job completion stats
            job_stats = db.query(
                func.date(ProcessingJob.created_at).label('date'),
                func.count(ProcessingJob.id).label('total_jobs'),
                func.sum(
                    func.case(
                        [(ProcessingJob.status == JobStatus.COMPLETED, 1)],
                        else_=0
                    )
                ).label('completed_jobs')
            ).filter(
                ProcessingJob.created_at >= start_date
            ).group_by(
                func.date(ProcessingJob.created_at)
            ).order_by('date').all()
            
            return {
                "daily_plates": [
                    {
                        "date": str(stat.date),
                        "count": stat.count,
                        "avg_confidence": round(float(stat.avg_confidence), 3)
                    } for stat in daily_stats
                ],
                "daily_jobs": [
                    {
                        "date": str(stat.date),
                        "total_jobs": stat.total_jobs,
                        "completed_jobs": stat.completed_jobs or 0
                    } for stat in job_stats
                ],
                "period_days": days
            }
            
        except Exception as e:
            logger.error(f"Error getting processing stats: {e}")
            return {}
    
    def get_accuracy_metrics(self, db: Session) -> Dict[str, Any]:
        """Get accuracy metrics and model performance"""
        try:
            # Confidence distribution
            confidence_ranges = [
                (0.9, 1.0, "Excellent"),
                (0.8, 0.9, "Very Good"),
                (0.7, 0.8, "Good"),
                (0.6, 0.7, "Fair"),
                (0.5, 0.6, "Poor"),
                (0.0, 0.5, "Very Poor")
            ]
            
            confidence_distribution = []
            for min_conf, max_conf, label in confidence_ranges:
                count = db.query(Plate).filter(
                    Plate.confidence >= min_conf,
                    Plate.confidence < max_conf
                ).count()
                confidence_distribution.append({
                    "range": label,
                    "min": min_conf,
                    "max": max_conf,
                    "count": count
                })
            
            # Average confidence by source type
            source_accuracy = db.query(
                Plate.source_type,
                func.avg(Plate.confidence).label('avg_confidence'),
                func.count(Plate.id).label('count')
            ).group_by(Plate.source_type).all()
            
            # Processing time analysis
            processing_times = db.query(
                func.avg(Plate.processing_time).label('avg_time'),
                func.min(Plate.processing_time).label('min_time'),
                func.max(Plate.processing_time).label('max_time')
            ).filter(Plate.processing_time.isnot(None)).first()
            
            return {
                "confidence_distribution": confidence_distribution,
                "source_accuracy": [
                    {
                        "source_type": stat.source_type,
                        "avg_confidence": round(float(stat.avg_confidence), 3),
                        "count": stat.count
                    } for stat in source_accuracy
                ],
                "processing_times": {
                    "average": round(float(processing_times.avg_time), 3) if processing_times.avg_time else 0,
                    "minimum": round(float(processing_times.min_time), 3) if processing_times.min_time else 0,
                    "maximum": round(float(processing_times.max_time), 3) if processing_times.max_time else 0
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting accuracy metrics: {e}")
            return {}
    
    def get_top_plates(self, db: Session, limit: int = 10, days: int = 30) -> List[Dict]:
        """Get most frequently detected license plates"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            top_plates = db.query(
                Plate.plate_number,
                func.count(Plate.id).label('detection_count'),
                func.avg(Plate.confidence).label('avg_confidence'),
                func.min(Plate.detected_at).label('first_detected'),
                func.max(Plate.detected_at).label('last_detected')
            ).filter(
                Plate.detected_at >= start_date,
                Plate.plate_number != ''  # Exclude empty plate numbers
            ).group_by(
                Plate.plate_number
            ).order_by(
                desc('detection_count')
            ).limit(limit).all()
            
            return [
                {
                    "plate_number": plate.plate_number,
                    "detection_count": plate.detection_count,
                    "avg_confidence": round(float(plate.avg_confidence), 3),
                    "first_detected": plate.first_detected.isoformat(),
                    "last_detected": plate.last_detected.isoformat()
                } for plate in top_plates
            ]
            
        except Exception as e:
            logger.error(f"Error getting top plates: {e}")
            return []
    
    def get_source_breakdown(self, db: Session, days: int = 30) -> Dict[str, Any]:
        """Get breakdown of detections by source type"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            source_stats = db.query(
                Plate.source_type,
                func.count(Plate.id).label('count'),
                func.avg(Plate.confidence).label('avg_confidence'),
                func.avg(Plate.processing_time).label('avg_processing_time')
            ).filter(
                Plate.detected_at >= start_date
            ).group_by(
                Plate.source_type
            ).all()
            
            return {
                "source_breakdown": [
                    {
                        "source_type": stat.source_type,
                        "count": stat.count,
                        "avg_confidence": round(float(stat.avg_confidence), 3),
                        "avg_processing_time": round(float(stat.avg_processing_time), 3) if stat.avg_processing_time else 0
                    } for stat in source_stats
                ],
                "period_days": days
            }
            
        except Exception as e:
            logger.error(f"Error getting source breakdown: {e}")
            return {}
    
    def get_confidence_distribution(self, db: Session) -> List[Dict]:
        """Get distribution of confidence scores"""
        try:
            # Create confidence bins
            bins = [(i/10, (i+1)/10) for i in range(10)]
            
            distribution = []
            for min_conf, max_conf in bins:
                count = db.query(Plate).filter(
                    Plate.confidence >= min_conf,
                    Plate.confidence < max_conf
                ).count()
                
                distribution.append({
                    "range": f"{min_conf:.1f}-{max_conf:.1f}",
                    "min": min_conf,
                    "max": max_conf,
                    "count": count
                })
            
            return distribution
            
        except Exception as e:
            logger.error(f"Error getting confidence distribution: {e}")
            return []
    
    def get_hourly_activity(self, db: Session, date: str = None) -> Dict[str, Any]:
        """Get hourly activity for a specific date or today"""
        try:
            if date:
                target_date = datetime.fromisoformat(date).date()
            else:
                target_date = datetime.now().date()
            
            hourly_stats = db.query(
                func.extract('hour', Plate.detected_at).label('hour'),
                func.count(Plate.id).label('count')
            ).filter(
                func.date(Plate.detected_at) == target_date
            ).group_by(
                func.extract('hour', Plate.detected_at)
            ).order_by('hour').all()
            
            # Create full 24-hour array
            hourly_data = [0] * 24
            for stat in hourly_stats:
                hourly_data[int(stat.hour)] = stat.count
            
            return {
                "date": str(target_date),
                "hourly_activity": [
                    {"hour": i, "count": hourly_data[i]} for i in range(24)
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting hourly activity: {e}")
            return {}
    
    def get_performance_trends(self, db: Session, days: int = 30) -> Dict[str, Any]:
        """Get performance trends over time"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Daily trends
            daily_trends = db.query(
                func.date(Plate.detected_at).label('date'),
                func.count(Plate.id).label('total_detections'),
                func.avg(Plate.confidence).label('avg_confidence'),
                func.avg(Plate.processing_time).label('avg_processing_time')
            ).filter(
                Plate.detected_at >= start_date
            ).group_by(
                func.date(Plate.detected_at)
            ).order_by('date').all()
            
            return {
                "daily_trends": [
                    {
                        "date": str(trend.date),
                        "total_detections": trend.total_detections,
                        "avg_confidence": round(float(trend.avg_confidence), 3),
                        "avg_processing_time": round(float(trend.avg_processing_time), 3) if trend.avg_processing_time else 0
                    } for trend in daily_trends
                ],
                "period_days": days
            }
            
        except Exception as e:
            logger.error(f"Error getting performance trends: {e}")
            return {}
    
    def get_error_analysis(self, db: Session, days: int = 7) -> Dict[str, Any]:
        """Get error analysis and failure patterns"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            # Failed jobs analysis
            failed_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.FAILED,
                ProcessingJob.created_at >= start_date
            ).all()
            
            # Low confidence detections
            low_confidence_count = db.query(Plate).filter(
                Plate.confidence < 0.5,
                Plate.detected_at >= start_date
            ).count()
            
            # Empty plate numbers
            empty_plates_count = db.query(Plate).filter(
                Plate.plate_number == '',
                Plate.detected_at >= start_date
            ).count()
            
            return {
                "failed_jobs": len(failed_jobs),
                "failed_job_details": [
                    {
                        "id": job.id,
                        "name": job.name,
                        "error_message": job.error_message,
                        "created_at": job.created_at.isoformat()
                    } for job in failed_jobs
                ],
                "low_confidence_detections": low_confidence_count,
                "empty_plate_numbers": empty_plates_count,
                "period_days": days
            }
            
        except Exception as e:
            logger.error(f"Error getting error analysis: {e}")
            return {}
    
    def _calculate_success_rate(self, db: Session) -> float:
        """Calculate overall success rate"""
        try:
            total_jobs = db.query(ProcessingJob).count()
            if total_jobs == 0:
                return 0.0
            
            completed_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.COMPLETED
            ).count()
            
            return (completed_jobs / total_jobs) * 100
            
        except Exception as e:
            logger.error(f"Error calculating success rate: {e}")
            return 0.0
