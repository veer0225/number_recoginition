"""
Processing job model for tracking batch processing tasks
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Job information
    source_type = Column(String(20), nullable=False)  # 'image', 'video', 'batch'
    source_files = Column(Text)  # JSON string of file paths
    total_files = Column(Integer, default=0)
    processed_files = Column(Integer, default=0)
    
    # Status and progress
    status = Column(Enum(JobStatus), default=JobStatus.PENDING)
    progress_percentage = Column(Float, default=0.0)
    
    # Results
    total_plates_detected = Column(Integer, default=0)
    successful_detections = Column(Integer, default=0)
    failed_detections = Column(Integer, default=0)
    
    # Timing
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    total_processing_time = Column(Float)  # Total time in seconds
    
    # Error information
    error_message = Column(Text)
    error_details = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    plates = relationship("Plate", back_populates="job")
    
    def __repr__(self):
        return f"<ProcessingJob(id={self.id}, name='{self.name}', status='{self.status}')>"
