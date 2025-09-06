"""
Pydantic schemas for processing job data
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.processing_job import JobStatus


class JobBase(BaseModel):
    name: str = Field(..., max_length=255, description="Job name")
    description: Optional[str] = Field(None, description="Job description")
    source_type: str = Field(..., description="Source type: image, video, or batch")
    source_files: Optional[str] = Field(None, description="Source files information")


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None)
    status: Optional[JobStatus] = Field(None)


class JobResponse(JobBase):
    id: int
    total_files: int = 0
    processed_files: int = 0
    status: JobStatus
    progress_percentage: float = 0.0
    total_plates_detected: int = 0
    successful_detections: int = 0
    failed_detections: int = 0
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    total_processing_time: Optional[float]
    error_message: Optional[str]
    error_details: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class JobProgress(BaseModel):
    job_id: int
    status: JobStatus
    progress_percentage: float
    processed_files: int
    total_files: int
    total_plates_detected: int
    estimated_time_remaining: Optional[float]
    current_file: Optional[str]


class JobStats(BaseModel):
    total_jobs: int
    completed_jobs: int
    failed_jobs: int
    pending_jobs: int
    processing_jobs: int
    average_processing_time: float
    total_plates_processed: int
    success_rate: float
