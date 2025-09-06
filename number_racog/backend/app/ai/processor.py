"""
Main ANPR processor that combines detection and OCR
"""

import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import time
from pathlib import Path
from loguru import logger

from .detector import LicensePlateDetector
from .ocr import OCRProcessor
from app.core.config import settings


class ANPRProcessor:
    """Main ANPR processor combining detection and OCR"""
    
    def __init__(self):
        self.detector = LicensePlateDetector()
        self.ocr = OCRProcessor()
        self.model_version = "1.0.0"
    
    def process_image(self, image: np.ndarray) -> List[Dict]:
        """
        Process a single image for license plate detection and recognition
        
        Args:
            image: Input image as numpy array
            
        Returns:
            List of detected and recognized license plates
        """
        start_time = time.time()
        results = []
        
        try:
            # Preprocess image
            processed_image = self.detector.preprocess_image(image)
            
            # Detect license plates
            detections = self.detector.detect_plates(processed_image)
            
            if not detections:
                logger.info("No license plates detected in image")
                return results
            
            # Process each detected plate
            for detection in detections:
                try:
                    # Crop the plate region
                    bbox = detection['bbox']
                    plate_image = self.detector.crop_plate(processed_image, bbox)
                    
                    if plate_image.size == 0:
                        continue
                    
                    # Perform OCR on the cropped plate
                    ocr_result = self.ocr.process_plate(plate_image)
                    
                    # Calculate overall confidence
                    overall_confidence = (detection['confidence'] + ocr_result['confidence']) / 2
                    
                    # Create result
                    result = {
                        'plate_number': ocr_result['text'],
                        'confidence': overall_confidence,
                        'detection_confidence': detection['confidence'],
                        'ocr_confidence': ocr_result['confidence'],
                        'bbox': bbox,
                        'is_valid': ocr_result['is_valid'],
                        'country': 'US',  # Default, can be enhanced
                        'processing_time': time.time() - start_time,
                        'model_version': self.model_version,
                        'raw_ocr_results': ocr_result['raw_results']
                    }
                    
                    results.append(result)
                    
                except Exception as e:
                    logger.error(f"Error processing individual plate: {e}")
                    continue
            
            processing_time = time.time() - start_time
            logger.info(f"Processed image in {processing_time:.2f}s, found {len(results)} plates")
            
        except Exception as e:
            logger.error(f"Error in image processing: {e}")
        
        return results
    
    def process_video_frame(self, frame: np.ndarray, frame_number: int = 0) -> List[Dict]:
        """
        Process a single video frame
        
        Args:
            frame: Video frame as numpy array
            frame_number: Frame number in the video
            
        Returns:
            List of detected plates with frame information
        """
        results = self.process_image(frame)
        
        # Add frame information to results
        for result in results:
            result['frame_number'] = frame_number
            result['source_type'] = 'video'
        
        return results
    
    def process_video(self, video_path: str, max_frames: Optional[int] = None) -> List[Dict]:
        """
        Process a video file for license plate detection
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to process (None for all)
            
        Returns:
            List of all detected plates from the video
        """
        all_results = []
        
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"Could not open video file: {video_path}")
            
            frame_count = 0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            logger.info(f"Processing video: {video_path} ({total_frames} frames)")
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Skip frames for faster processing (process every 10th frame)
                if frame_count % 10 == 0:
                    results = self.process_video_frame(frame, frame_count)
                    all_results.extend(results)
                
                frame_count += 1
                
                # Check max_frames limit
                if max_frames and frame_count >= max_frames:
                    break
                
                # Progress logging
                if frame_count % 100 == 0:
                    progress = (frame_count / total_frames) * 100
                    logger.info(f"Video processing progress: {progress:.1f}%")
            
            cap.release()
            logger.info(f"Video processing completed. Processed {frame_count} frames, found {len(all_results)} plates")
            
        except Exception as e:
            logger.error(f"Error processing video: {e}")
        
        return all_results
    
    def process_batch(self, image_paths: List[str]) -> Dict:
        """
        Process a batch of images
        
        Args:
            image_paths: List of image file paths
            
        Returns:
            Dictionary with batch processing results
        """
        start_time = time.time()
        all_results = []
        successful = 0
        failed = 0
        
        logger.info(f"Starting batch processing of {len(image_paths)} images")
        
        for i, image_path in enumerate(image_paths):
            try:
                # Load image
                image = cv2.imread(image_path)
                if image is None:
                    logger.warning(f"Could not load image: {image_path}")
                    failed += 1
                    continue
                
                # Process image
                results = self.process_image(image)
                
                # Add source file information
                for result in results:
                    result['source_file'] = image_path
                    result['source_type'] = 'image'
                
                all_results.extend(results)
                successful += 1
                
                # Progress logging
                if (i + 1) % 10 == 0:
                    progress = ((i + 1) / len(image_paths)) * 100
                    logger.info(f"Batch processing progress: {progress:.1f}%")
                
            except Exception as e:
                logger.error(f"Error processing image {image_path}: {e}")
                failed += 1
        
        total_time = time.time() - start_time
        
        batch_result = {
            'total_images': len(image_paths),
            'successful': successful,
            'failed': failed,
            'total_plates': len(all_results),
            'processing_time': total_time,
            'results': all_results
        }
        
        logger.info(f"Batch processing completed in {total_time:.2f}s")
        logger.info(f"Success: {successful}, Failed: {failed}, Plates found: {len(all_results)}")
        
        return batch_result
    
    def get_processing_stats(self) -> Dict:
        """
        Get processing statistics and model information
        
        Returns:
            Dictionary with processing statistics
        """
        return {
            'model_version': self.model_version,
            'detector_model': self.detector.model_path,
            'ocr_languages': self.ocr.languages,
            'confidence_threshold': self.detector.confidence_threshold,
            'supported_formats': settings.ALLOWED_EXTENSIONS
        }
