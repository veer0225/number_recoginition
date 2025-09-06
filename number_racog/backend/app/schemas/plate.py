"""
Pydantic schemas for license plate data
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class PlateBase(BaseModel):
    plate_number: str = Field(..., max_length=20, description="License plate number")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")
    country: str = Field(default="US", max_length=10, description="Country code")
    state: Optional[str] = Field(None, max_length=50, description="State or province")
    source_type: str = Field(..., description="Source type: image, video, or camera")
    source_file: Optional[str] = Field(None, max_length=255, description="Source file name")
    frame_number: Optional[int] = Field(None, description="Frame number for video sources")
    x_min: Optional[int] = Field(None, description="Bounding box x_min coordinate")
    y_min: Optional[int] = Field(None, description="Bounding box y_min coordinate")
    x_max: Optional[int] = Field(None, description="Bounding box x_max coordinate")
    y_max: Optional[int] = Field(None, description="Bounding box y_max coordinate")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")
    model_version: Optional[str] = Field(None, max_length=50, description="Model version used")
    vehicle_type: Optional[str] = Field(None, max_length=50, description="Vehicle type")
    color: Optional[str] = Field(None, max_length=50, description="Vehicle color")
    make: Optional[str] = Field(None, max_length=100, description="Vehicle make")
    model: Optional[str] = Field(None, max_length=100, description="Vehicle model")
    notes: Optional[str] = Field(None, description="Additional notes")


class PlateCreate(PlateBase):
    pass


class PlateUpdate(BaseModel):
    plate_number: Optional[str] = Field(None, max_length=20)
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    country: Optional[str] = Field(None, max_length=10)
    state: Optional[str] = Field(None, max_length=50)
    vehicle_type: Optional[str] = Field(None, max_length=50)
    color: Optional[str] = Field(None, max_length=50)
    make: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    is_verified: Optional[bool] = Field(None, description="Whether the plate is verified")
    is_blacklisted: Optional[bool] = Field(None, description="Whether the plate is blacklisted")
    notes: Optional[str] = Field(None, description="Additional notes")


class PlateResponse(PlateBase):
    id: int
    detected_at: datetime
    created_at: datetime
    updated_at: Optional[datetime]
    is_verified: bool = False
    is_blacklisted: bool = False
    user_id: Optional[int] = None
    job_id: Optional[int] = None

    class Config:
        from_attributes = True


class PlateStats(BaseModel):
    total_plates: int
    verified_plates: int
    blacklisted_plates: int
    average_confidence: float
    plates_today: int
    plates_this_week: int
    plates_this_month: int
    top_countries: List[dict]
    source_breakdown: List[dict]
    confidence_distribution: List[dict]


class PlateSearchResult(BaseModel):
    plate_number: str
    count: int
    first_detected: datetime
    last_detected: datetime
    total_detections: int
    average_confidence: float
    is_blacklisted: bool
    is_verified: bool
