"""
Job service for managing processing jobs
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from datetime import datetime
from loguru import logger

from app.models.processing_job import ProcessingJob, JobStatus
from app.schemas.job import JobCreate, JobUpdate, JobStats


class JobService:
    """Service for managing processing job operations"""
    
    def get_jobs(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[JobStatus] = None,
        source_type: Optional[str] = None
    ) -> List[ProcessingJob]:
        """Get jobs with filtering options"""
        try:
            query = db.query(ProcessingJob)
            
            # Apply filters
            if status:
                query = query.filter(ProcessingJob.status == status)
            
            if source_type:
                query = query.filter(ProcessingJob.source_type == source_type)
            
            # Order by creation time (newest first)
            query = query.order_by(desc(ProcessingJob.created_at))
            
            # Apply pagination
            return query.offset(skip).limit(limit).all()
            
        except Exception as e:
            logger.error(f"Error getting jobs: {e}")
            return []
    
    def get_job_by_id(self, db: Session, job_id: int) -> Optional[ProcessingJob]:
        """Get a specific job by ID"""
        try:
            return db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        except Exception as e:
            logger.error(f"Error getting job {job_id}: {e}")
            return None
    
    def create_job(self, db: Session, job_data: JobCreate) -> ProcessingJob:
        """Create a new processing job"""
        try:
            job = ProcessingJob(**job_data.dict())
            db.add(job)
            db.commit()
            db.refresh(job)
            
            logger.info(f"Created new job: {job.name}")
            return job
            
        except Exception as e:
            logger.error(f"Error creating job: {e}")
            db.rollback()
            raise
    
    def update_job(self, db: Session, job: ProcessingJob, job_update: JobUpdate) -> ProcessingJob:
        """Update an existing job"""
        try:
            update_data = job_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(job, field, value)
            
            db.commit()
            db.refresh(job)
            
            logger.info(f"Updated job {job.id}")
            return job
            
        except Exception as e:
            logger.error(f"Error updating job {job.id}: {e}")
            db.rollback()
            raise
    
    def delete_job(self, db: Session, job: ProcessingJob):
        """Delete a job"""
        try:
            db.delete(job)
            db.commit()
            
            logger.info(f"Deleted job {job.id}")
            
        except Exception as e:
            logger.error(f"Error deleting job {job.id}: {e}")
            db.rollback()
            raise
    
    def cancel_job(self, db: Session, job: ProcessingJob):
        """Cancel a running job"""
        try:
            job.status = JobStatus.CANCELLED
            job.completed_at = datetime.utcnow()
            db.commit()
            db.refresh(job)
            
            logger.info(f"Cancelled job {job.id}")
            
        except Exception as e:
            logger.error(f"Error cancelling job {job.id}: {e}")
            db.rollback()
            raise
    
    def get_job_progress(self, db: Session, job: ProcessingJob) -> Dict[str, Any]:
        """Get progress information for a job"""
        try:
            progress_data = {
                "job_id": job.id,
                "status": job.status,
                "progress_percentage": job.progress_percentage,
                "processed_files": job.processed_files,
                "total_files": job.total_files,
                "total_plates_detected": job.total_plates_detected,
                "current_file": None,
                "estimated_time_remaining": None
            }
            
            # Calculate estimated time remaining for running jobs
            if job.status == JobStatus.PROCESSING and job.started_at:
                elapsed_time = (datetime.utcnow() - job.started_at).total_seconds()
                if job.processed_files > 0:
                    avg_time_per_file = elapsed_time / job.processed_files
                    remaining_files = job.total_files - job.processed_files
                    progress_data["estimated_time_remaining"] = avg_time_per_file * remaining_files
            
            return progress_data
            
        except Exception as e:
            logger.error(f"Error getting job progress {job.id}: {e}")
            return {}
    
    def get_job_results(self, db: Session, job: ProcessingJob, skip: int = 0, limit: int = 100) -> List[Dict]:
        """Get results (detected plates) for a job"""
        try:
            from app.models.plate import Plate
            
            plates = db.query(Plate).filter(
                Plate.job_id == job.id
            ).offset(skip).limit(limit).all()
            
            results = []
            for plate in plates:
                results.append({
                    "id": plate.id,
                    "plate_number": plate.plate_number,
                    "confidence": plate.confidence,
                    "detected_at": plate.detected_at,
                    "source_file": plate.source_file,
                    "frame_number": plate.frame_number,
                    "bbox": [plate.x_min, plate.y_min, plate.x_max, plate.y_max] if all([
                        plate.x_min, plate.y_min, plate.x_max, plate.y_max
                    ]) else None
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error getting job results {job.id}: {e}")
            return []
    
    def get_job_stats(self, db: Session) -> JobStats:
        """Get job statistics"""
        try:
            # Basic counts
            total_jobs = db.query(ProcessingJob).count()
            completed_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.COMPLETED
            ).count()
            failed_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.FAILED
            ).count()
            pending_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.PENDING
            ).count()
            processing_jobs = db.query(ProcessingJob).filter(
                ProcessingJob.status == JobStatus.PROCESSING
            ).count()
            
            # Average processing time
            avg_time_result = db.query(func.avg(ProcessingJob.total_processing_time)).filter(
                ProcessingJob.total_processing_time.isnot(None)
            ).scalar()
            average_processing_time = float(avg_time_result) if avg_time_result else 0.0
            
            # Total plates processed
            total_plates_result = db.query(func.sum(ProcessingJob.total_plates_detected)).scalar()
            total_plates_processed = int(total_plates_result) if total_plates_result else 0
            
            # Success rate
            success_rate = (completed_jobs / total_jobs * 100) if total_jobs > 0 else 0.0
            
            return JobStats(
                total_jobs=total_jobs,
                completed_jobs=completed_jobs,
                failed_jobs=failed_jobs,
                pending_jobs=pending_jobs,
                processing_jobs=processing_jobs,
                average_processing_time=average_processing_time,
                total_plates_processed=total_plates_processed,
                success_rate=success_rate
            )
            
        except Exception as e:
            logger.error(f"Error getting job stats: {e}")
            return JobStats(
                total_jobs=0,
                completed_jobs=0,
                failed_jobs=0,
                pending_jobs=0,
                processing_jobs=0,
                average_processing_time=0.0,
                total_plates_processed=0,
                success_rate=0.0
            )
    
    def update_job_progress(self, db: Session, job_id: int, progress: float, processed_files: int = None):
        """Update job progress"""
        try:
            job = self.get_job_by_id(db, job_id)
            if not job:
                return
            
            job.progress_percentage = progress
            if processed_files is not None:
                job.processed_files = processed_files
            
            db.commit()
            db.refresh(job)
            
        except Exception as e:
            logger.error(f"Error updating job progress {job_id}: {e}")
            db.rollback()
    
    def mark_job_completed(self, db: Session, job_id: int, total_plates: int = 0, processing_time: float = None):
        """Mark job as completed"""
        try:
            job = self.get_job_by_id(db, job_id)
            if not job:
                return
            
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.utcnow()
            job.total_plates_detected = total_plates
            job.successful_detections = total_plates
            job.progress_percentage = 100.0
            
            if processing_time is not None:
                job.total_processing_time = processing_time
            
            db.commit()
            db.refresh(job)
            
            logger.info(f"Marked job {job_id} as completed with {total_plates} plates")
            
        except Exception as e:
            logger.error(f"Error marking job {job_id} as completed: {e}")
            db.rollback()
    
    def mark_job_failed(self, db: Session, job_id: int, error_message: str):
        """Mark job as failed"""
        try:
            job = self.get_job_by_id(db, job_id)
            if not job:
                return
            
            job.status = JobStatus.FAILED
            job.completed_at = datetime.utcnow()
            job.error_message = error_message
            
            db.commit()
            db.refresh(job)
            
            logger.error(f"Marked job {job_id} as failed: {error_message}")
            
        except Exception as e:
            logger.error(f"Error marking job {job_id} as failed: {e}")
            db.rollback()
