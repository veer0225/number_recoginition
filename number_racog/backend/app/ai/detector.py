"""
License plate detection using YOLO
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Optional
import torch
from pathlib import Path
from loguru import logger
from app.core.config import settings


class LicensePlateDetector:
    """YOLO-based license plate detector"""
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or settings.YOLO_MODEL_PATH
        self.model = None
        self.confidence_threshold = settings.CONFIDENCE_THRESHOLD
        self._load_model()
    
    def _load_model(self):
        """Load the YOLO model"""
        try:
            if Path(self.model_path).exists():
                self.model = YOLO(self.model_path)
                logger.info(f"Loaded YOLO model from {self.model_path}")
            else:
                # Use pre-trained YOLOv8 model as fallback
                self.model = YOLO('yolov8n.pt')
                logger.warning(f"Model file not found at {self.model_path}, using pre-trained YOLOv8")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
    
    def detect_plates(self, image: np.ndarray) -> List[dict]:
        """
        Detect license plates in an image
        
        Args:
            image: Input image as numpy array
            
        Returns:
            List of detected plates with bounding boxes and confidence scores
        """
        try:
            if self.model is None:
                raise ValueError("Model not loaded")
            
            # Run inference
            results = self.model(image, conf=self.confidence_threshold)
            
            detections = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Extract bounding box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        detection = {
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'confidence': float(confidence),
                            'class_id': class_id,
                            'class_name': self.model.names[class_id] if hasattr(self.model, 'names') else 'license_plate'
                        }
                        detections.append(detection)
            
            logger.info(f"Detected {len(detections)} license plates")
            return detections
            
        except Exception as e:
            logger.error(f"Error in plate detection: {e}")
            return []
    
    def crop_plate(self, image: np.ndarray, bbox: List[int]) -> np.ndarray:
        """
        Crop license plate from image using bounding box
        
        Args:
            image: Input image
            bbox: Bounding box [x1, y1, x2, y2]
            
        Returns:
            Cropped plate image
        """
        x1, y1, x2, y2 = bbox
        
        # Ensure coordinates are within image bounds
        h, w = image.shape[:2]
        x1 = max(0, min(x1, w))
        y1 = max(0, min(y1, h))
        x2 = max(0, min(x2, w))
        y2 = max(0, min(y2, h))
        
        return image[y1:y2, x1:x2]
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better detection
        
        Args:
            image: Input image
            
        Returns:
            Preprocessed image
        """
        # Convert to RGB if needed
        if len(image.shape) == 3 and image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Resize if too large
        h, w = image.shape[:2]
        max_size = 1920
        if max(h, w) > max_size:
            scale = max_size / max(h, w)
            new_w = int(w * scale)
            new_h = int(h * scale)
            image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        return image
    
    def visualize_detections(self, image: np.ndarray, detections: List[dict]) -> np.ndarray:
        """
        Draw bounding boxes on image
        
        Args:
            image: Input image
            detections: List of detections
            
        Returns:
            Image with drawn bounding boxes
        """
        vis_image = image.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            confidence = detection['confidence']
            
            x1, y1, x2, y2 = bbox
            
            # Draw bounding box
            cv2.rectangle(vis_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw confidence score
            label = f"Plate: {confidence:.2f}"
            cv2.putText(vis_image, label, (x1, y1 - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        return vis_image
