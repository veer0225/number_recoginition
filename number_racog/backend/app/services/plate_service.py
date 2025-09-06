"""
Plate service for managing license plate data
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc, and_, or_
from datetime import datetime, timedelta
from loguru import logger

from app.models.plate import Plate
from app.schemas.plate import PlateCreate, PlateUpdate, PlateStats


class PlateService:
    """Service for managing license plate operations"""
    
    def get_plates(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        country: Optional[str] = None,
        min_confidence: Optional[float] = None,
        source_type: Optional[str] = None,
        verified_only: bool = False
    ) -> List[Plate]:
        """Get plates with filtering options"""
        try:
            query = db.query(Plate)
            
            # Apply filters
            if search:
                query = query.filter(
                    or_(
                        Plate.plate_number.ilike(f"%{search}%"),
                        Plate.source_file.ilike(f"%{search}%")
                    )
                )
            
            if country:
                query = query.filter(Plate.country == country)
            
            if min_confidence:
                query = query.filter(Plate.confidence >= min_confidence)
            
            if source_type:
                query = query.filter(Plate.source_type == source_type)
            
            if verified_only:
                query = query.filter(Plate.is_verified == True)
            
            # Order by detection time (newest first)
            query = query.order_by(desc(Plate.detected_at))
            
            # Apply pagination
            return query.offset(skip).limit(limit).all()
            
        except Exception as e:
            logger.error(f"Error getting plates: {e}")
            return []
    
    def get_plate_by_id(self, db: Session, plate_id: int) -> Optional[Plate]:
        """Get a specific plate by ID"""
        try:
            return db.query(Plate).filter(Plate.id == plate_id).first()
        except Exception as e:
            logger.error(f"Error getting plate {plate_id}: {e}")
            return None
    
    def create_plate(self, db: Session, plate_data: PlateCreate) -> Plate:
        """Create a new plate record"""
        try:
            plate = Plate(**plate_data.dict())
            db.add(plate)
            db.commit()
            db.refresh(plate)
            return plate
        except Exception as e:
            logger.error(f"Error creating plate: {e}")
            db.rollback()
            raise
    
    def update_plate(self, db: Session, plate: Plate, plate_update: PlateUpdate) -> Plate:
        """Update an existing plate record"""
        try:
            update_data = plate_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(plate, field, value)
            
            db.commit()
            db.refresh(plate)
            return plate
        except Exception as e:
            logger.error(f"Error updating plate {plate.id}: {e}")
            db.rollback()
            raise
    
    def delete_plate(self, db: Session, plate: Plate):
        """Delete a plate record"""
        try:
            db.delete(plate)
            db.commit()
        except Exception as e:
            logger.error(f"Error deleting plate {plate.id}: {e}")
            db.rollback()
            raise
    
    def search_plate_number(self, db: Session, plate_number: str) -> List[Plate]:
        """Search for plates by plate number"""
        try:
            return db.query(Plate).filter(
                Plate.plate_number.ilike(f"%{plate_number}%")
            ).order_by(desc(Plate.detected_at)).all()
        except Exception as e:
            logger.error(f"Error searching for plate {plate_number}: {e}")
            return []
    
    def get_plate_stats(self, db: Session) -> PlateStats:
        """Get comprehensive plate statistics"""
        try:
            # Basic counts
            total_plates = db.query(Plate).count()
            verified_plates = db.query(Plate).filter(Plate.is_verified == True).count()
            blacklisted_plates = db.query(Plate).filter(Plate.is_blacklisted == True).count()
            
            # Average confidence
            avg_confidence_result = db.query(func.avg(Plate.confidence)).scalar()
            average_confidence = float(avg_confidence_result) if avg_confidence_result else 0.0
            
            # Time-based counts
            today = datetime.now().date()
            week_ago = today - timedelta(days=7)
            month_ago = today - timedelta(days=30)
            
            plates_today = db.query(Plate).filter(
                func.date(Plate.detected_at) == today
            ).count()
            
            plates_this_week = db.query(Plate).filter(
                func.date(Plate.detected_at) >= week_ago
            ).count()
            
            plates_this_month = db.query(Plate).filter(
                func.date(Plate.detected_at) >= month_ago
            ).count()
            
            # Top countries
            top_countries = db.query(
                Plate.country,
                func.count(Plate.id).label('count')
            ).group_by(Plate.country).order_by(desc('count')).limit(10).all()
            
            top_countries_list = [
                {"country": country, "count": count} 
                for country, count in top_countries
            ]
            
            # Source breakdown
            source_breakdown = db.query(
                Plate.source_type,
                func.count(Plate.id).label('count')
            ).group_by(Plate.source_type).all()
            
            source_breakdown_list = [
                {"source_type": source_type, "count": count}
                for source_type, count in source_breakdown
            ]
            
            # Confidence distribution
            confidence_ranges = [
                (0.0, 0.2, "Very Low"),
                (0.2, 0.4, "Low"),
                (0.4, 0.6, "Medium"),
                (0.6, 0.8, "High"),
                (0.8, 1.0, "Very High")
            ]
            
            confidence_distribution = []
            for min_conf, max_conf, label in confidence_ranges:
                count = db.query(Plate).filter(
                    and_(
                        Plate.confidence >= min_conf,
                        Plate.confidence < max_conf
                    )
                ).count()
                confidence_distribution.append({
                    "range": label,
                    "min": min_conf,
                    "max": max_conf,
                    "count": count
                })
            
            return PlateStats(
                total_plates=total_plates,
                verified_plates=verified_plates,
                blacklisted_plates=blacklisted_plates,
                average_confidence=average_confidence,
                plates_today=plates_today,
                plates_this_week=plates_this_week,
                plates_this_month=plates_this_month,
                top_countries=top_countries_list,
                source_breakdown=source_breakdown_list,
                confidence_distribution=confidence_distribution
            )
            
        except Exception as e:
            logger.error(f"Error getting plate stats: {e}")
            # Return empty stats on error
            return PlateStats(
                total_plates=0,
                verified_plates=0,
                blacklisted_plates=0,
                average_confidence=0.0,
                plates_today=0,
                plates_this_week=0,
                plates_this_month=0,
                top_countries=[],
                source_breakdown=[],
                confidence_distribution=[]
            )
    
    def export_to_csv(self, db: Session, start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
        """Export plates data to CSV format"""
        try:
            import csv
            import io
            
            query = db.query(Plate)
            
            # Apply date filters if provided
            if start_date:
                start_dt = datetime.fromisoformat(start_date)
                query = query.filter(Plate.detected_at >= start_dt)
            
            if end_date:
                end_dt = datetime.fromisoformat(end_date)
                query = query.filter(Plate.detected_at <= end_dt)
            
            plates = query.order_by(desc(Plate.detected_at)).all()
            
            # Create CSV content
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow([
                'ID', 'Plate Number', 'Confidence', 'Country', 'State',
                'Source Type', 'Source File', 'Frame Number',
                'X Min', 'Y Min', 'X Max', 'Y Max',
                'Processing Time', 'Model Version', 'Vehicle Type',
                'Color', 'Make', 'Model', 'Is Verified', 'Is Blacklisted',
                'Detected At', 'Created At', 'Notes'
            ])
            
            # Write data rows
            for plate in plates:
                writer.writerow([
                    plate.id,
                    plate.plate_number,
                    plate.confidence,
                    plate.country,
                    plate.state,
                    plate.source_type,
                    plate.source_file,
                    plate.frame_number,
                    plate.x_min,
                    plate.y_min,
                    plate.x_max,
                    plate.y_max,
                    plate.processing_time,
                    plate.model_version,
                    plate.vehicle_type,
                    plate.color,
                    plate.make,
                    plate.model,
                    plate.is_verified,
                    plate.is_blacklisted,
                    plate.detected_at.isoformat() if plate.detected_at else '',
                    plate.created_at.isoformat() if plate.created_at else '',
                    plate.notes
                ])
            
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"Error exporting plates to CSV: {e}")
            return ""
    
    def get_plates_by_job(self, db: Session, job_id: int) -> List[Plate]:
        """Get all plates associated with a processing job"""
        try:
            return db.query(Plate).filter(Plate.job_id == job_id).all()
        except Exception as e:
            logger.error(f"Error getting plates for job {job_id}: {e}")
            return []
    
    def get_plates_by_user(self, db: Session, user_id: int) -> List[Plate]:
        """Get all plates processed by a specific user"""
        try:
            return db.query(Plate).filter(Plate.user_id == user_id).all()
        except Exception as e:
            logger.error(f"Error getting plates for user {user_id}: {e}")
            return []
    
    def get_recent_plates(self, db: Session, limit: int = 10) -> List[Plate]:
        """Get recently detected plates"""
        try:
            return db.query(Plate).order_by(desc(Plate.detected_at)).limit(limit).all()
        except Exception as e:
            logger.error(f"Error getting recent plates: {e}")
            return []
