"""
Standalone upload endpoints for image and video processing
Uses mock AI detection for testing without heavy ML dependencies
"""

import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
import cv2
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func
from loguru import logger

from app.core.database_standalone import get_db
from app.core.config_standalone import standalone_settings
from app.ai.mock_detector import MockProcessor
from app.models.plate import Plate
from app.models.processing_job import ProcessingJob, JobStatus
from app.services.file_service import FileService
from app.schemas.plate import PlateCreate, PlateResponse
from app.schemas.job import JobResponse

router = APIRouter()

# Initialize services
processor = MockProcessor()  # Use mock processor for standalone mode
file_service = FileService()


@router.post("/image", response_model=List[PlateResponse])
async def upload_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a single image for license plate detection
    """
    try:
        # Validate file
        if not file_service.is_valid_image(file):
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Save uploaded file
        file_path = await file_service.save_upload_file(file)
        
        # Load and process image
        image = cv2.imread(file_path)
        if image is None:
            raise HTTPException(status_code=400, detail="Could not load image")
        
        # Process image with mock AI
        results = processor.process_image(image)
        
        # Save results to database
        plates = []
        for result in results:
            plate_data = PlateCreate(
                plate_number=result['plate_number'],
                confidence=result['confidence'],
                source_type='image',
                source_file=file.filename,
                x_min=result['bbox'][0],
                y_min=result['bbox'][1],
                x_max=result['bbox'][2],
                y_max=result['bbox'][3],
                processing_time=result['processing_time'],
                model_version=result['model_version']
            )
            
            plate = Plate(**plate_data.dict())
            db.add(plate)
            plates.append(plate)
        
        db.commit()
        
        # Clean up uploaded file
        background_tasks.add_task(file_service.cleanup_file, file_path)
        
        logger.info(f"Processed image {file.filename}, found {len(plates)} plates")
        
        return [PlateResponse.from_orm(plate) for plate in plates]
        
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video", response_model=JobResponse)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    max_frames: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload and process a video file for license plate detection
    """
    try:
        # Validate file
        if not file_service.is_valid_video(file):
            raise HTTPException(status_code=400, detail="Invalid video file")
        
        # Create processing job
        job = ProcessingJob(
            name=f"Video processing: {file.filename}",
            description=f"Processing video file {file.filename}",
            source_type="video",
            source_files=file.filename,
            status=JobStatus.PENDING
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        
        # Save uploaded file
        file_path = await file_service.save_upload_file(file)
        
        # Start background processing
        background_tasks.add_task(
            process_video_background,
            job.id,
            file_path,
            max_frames,
            db
        )
        
        logger.info(f"Started video processing job {job.id} for {file.filename}")
        
        return JobResponse.from_orm(job)
        
    except Exception as e:
        logger.error(f"Error starting video processing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=JobResponse)
async def upload_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process multiple images in batch
    """
    try:
        # Validate files
        valid_files = []
        for file in files:
            if file_service.is_valid_image(file):
                valid_files.append(file)
            else:
                logger.warning(f"Skipping invalid file: {file.filename}")
        
        if not valid_files:
            raise HTTPException(status_code=400, detail="No valid image files provided")
        
        # Create processing job
        job = ProcessingJob(
            name=f"Batch processing: {len(valid_files)} images",
            description=f"Processing {len(valid_files)} image files",
            source_type="batch",
            total_files=len(valid_files),
            status=JobStatus.PENDING
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        
        # Save uploaded files
        file_paths = []
        for file in valid_files:
            file_path = await file_service.save_upload_file(file)
            file_paths.append(file_path)
        
        # Start background processing
        background_tasks.add_task(
            process_batch_background,
            job.id,
            file_paths,
            db
        )
        
        logger.info(f"Started batch processing job {job.id} for {len(valid_files)} files")
        
        return JobResponse.from_orm(job)
        
    except Exception as e:
        logger.error(f"Error starting batch processing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def process_video_background(job_id: int, file_path: str, max_frames: Optional[int], db: Session):
    """Background task for video processing"""
    try:
        # Update job status
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return
        
        job.status = JobStatus.PROCESSING
        job.started_at = func.now()
        db.commit()
        
        # Process video with mock AI
        results = process_video_mock(file_path, max_frames)
        
        # Save results to database
        plates_count = 0
        for result in results:
            plate_data = PlateCreate(
                plate_number=result['plate_number'],
                confidence=result['confidence'],
                source_type='video',
                source_file=os.path.basename(file_path),
                frame_number=result.get('frame_number', 0),
                x_min=result['bbox'][0],
                y_min=result['bbox'][1],
                x_max=result['bbox'][2],
                y_max=result['bbox'][3],
                processing_time=result['processing_time'],
                model_version=result['model_version'],
                job_id=job_id
            )
            
            plate = Plate(**plate_data.dict())
            db.add(plate)
            plates_count += 1
        
        # Update job status
        job.status = JobStatus.COMPLETED
        job.completed_at = func.now()
        job.total_plates_detected = plates_count
        job.successful_detections = plates_count
        job.progress_percentage = 100.0
        db.commit()
        
        # Clean up file
        file_service.cleanup_file(file_path)
        
        logger.info(f"Completed video processing job {job_id}, found {plates_count} plates")
        
    except Exception as e:
        logger.error(f"Error in video processing background task: {e}")
        
        # Update job status to failed
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            db.commit()


async def process_batch_background(job_id: int, file_paths: List[str], db: Session):
    """Background task for batch processing"""
    try:
        # Update job status
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return
        
        job.status = JobStatus.PROCESSING
        job.started_at = func.now()
        db.commit()
        
        # Process batch with mock AI
        batch_result = process_batch_mock(file_paths)
        
        # Save results to database
        plates_count = 0
        for result in batch_result['results']:
            plate_data = PlateCreate(
                plate_number=result['plate_number'],
                confidence=result['confidence'],
                source_type='image',
                source_file=os.path.basename(result['source_file']),
                x_min=result['bbox'][0],
                y_min=result['bbox'][1],
                x_max=result['bbox'][2],
                y_max=result['bbox'][3],
                processing_time=result['processing_time'],
                model_version=result['model_version'],
                job_id=job_id
            )
            
            plate = Plate(**plate_data.dict())
            db.add(plate)
            plates_count += 1
        
        # Update job status
        job.status = JobStatus.COMPLETED
        job.completed_at = func.now()
        job.processed_files = batch_result['successful']
        job.total_plates_detected = plates_count
        job.successful_detections = plates_count
        job.failed_detections = batch_result['failed']
        job.progress_percentage = 100.0
        job.total_processing_time = batch_result['processing_time']
        db.commit()
        
        # Clean up files
        for file_path in file_paths:
            file_service.cleanup_file(file_path)
        
        logger.info(f"Completed batch processing job {job_id}, found {plates_count} plates")
        
    except Exception as e:
        logger.error(f"Error in batch processing background task: {e}")
        
        # Update job status to failed
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            db.commit()


def process_video_mock(file_path: str, max_frames: Optional[int] = None) -> List[dict]:
    """Mock video processing function"""
    import random
    
    # Simulate video processing
    results = []
    
    # Generate random number of frames to process
    total_frames = random.randint(10, 50)
    if max_frames:
        total_frames = min(total_frames, max_frames)
    
    # Process every 5th frame
    for frame_num in range(0, total_frames, 5):
        # Generate mock detection
        result = {
            'plate_number': f"MOCK{random.randint(100, 999)}",
            'confidence': random.uniform(0.7, 0.95),
            'bbox': [random.randint(0, 100), random.randint(0, 100), 
                    random.randint(150, 300), random.randint(120, 200)],
            'frame_number': frame_num,
            'processing_time': random.uniform(0.1, 0.3),
            'model_version': 'mock-v1.0'
        }
        results.append(result)
    
    return results


def process_batch_mock(file_paths: List[str]) -> dict:
    """Mock batch processing function"""
    import random
    import time
    
    start_time = time.time()
    results = []
    successful = 0
    failed = 0
    
    for file_path in file_paths:
        try:
            # Simulate processing each file
            num_detections = random.randint(1, 3)
            
            for i in range(num_detections):
                result = {
                    'plate_number': f"MOCK{random.randint(100, 999)}",
                    'confidence': random.uniform(0.7, 0.95),
                    'bbox': [random.randint(0, 100), random.randint(0, 100), 
                            random.randint(150, 300), random.randint(120, 200)],
                    'source_file': file_path,
                    'processing_time': random.uniform(0.1, 0.3),
                    'model_version': 'mock-v1.0'
                }
                results.append(result)
            
            successful += 1
            
        except Exception:
            failed += 1
    
    processing_time = time.time() - start_time
    
    return {
        'results': results,
        'successful': successful,
        'failed': failed,
        'processing_time': processing_time
    }
