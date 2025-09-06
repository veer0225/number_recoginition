"""
Plate model for storing recognized license plates
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Plate(Base):
    __tablename__ = "plates"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(20), nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    country = Column(String(10), default="US")
    state = Column(String(50))
    
    # Image/Video information
    source_type = Column(String(20), nullable=False)  # 'image', 'video', 'camera'
    source_file = Column(String(255))
    frame_number = Column(Integer)  # For video sources
    
    # Detection coordinates
    x_min = Column(Integer)
    y_min = Column(Integer)
    x_max = Column(Integer)
    y_max = Column(Integer)
    
    # Processing information
    processing_time = Column(Float)  # Time taken to process in seconds
    model_version = Column(String(50))
    
    # Additional metadata
    vehicle_type = Column(String(50))  # 'car', 'truck', 'motorcycle', etc.
    color = Column(String(50))
    make = Column(String(100))
    model = Column(String(100))
    
    # Timestamps
    detected_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # User who processed this
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="plates")
    
    # Processing job
    job_id = Column(Integer, ForeignKey("processing_jobs.id"))
    job = relationship("ProcessingJob", back_populates="plates")
    
    # Status
    is_verified = Column(Boolean, default=False)
    is_blacklisted = Column(Boolean, default=False)
    notes = Column(Text)
    
    def __repr__(self):
        return f"<Plate(id={self.id}, number='{self.plate_number}', confidence={self.confidence})>"
