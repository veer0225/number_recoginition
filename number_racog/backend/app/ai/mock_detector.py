"""
Mock AI detector for testing without heavy ML dependencies
"""

import random
import string
from typing import List, Dict, Any
import cv2
import numpy as np
from datetime import datetime

class MockDetector:
    """Mock license plate detector for testing purposes"""
    
    def __init__(self):
        self.confidence_threshold = 0.5
        
    def detect_plates(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Mock plate detection - returns random plate detections
        """
        height, width = image.shape[:2]
        
        # Generate 1-3 random detections
        num_detections = random.randint(1, 3)
        detections = []
        
        for i in range(num_detections):
            # Generate random bounding box
            x_min = random.randint(0, width // 2)
            y_min = random.randint(0, height // 2)
            x_max = x_min + random.randint(50, 150)
            y_max = y_min + random.randint(20, 40)
            
            # Ensure coordinates are within image bounds
            x_max = min(x_max, width)
            y_max = min(y_max, height)
            
            # Generate random confidence
            confidence = random.uniform(0.6, 0.95)
            
            detection = {
                'bbox': [x_min, y_min, x_max, y_max],
                'confidence': confidence,
                'class_id': 0,
                'class_name': 'license_plate'
            }
            detections.append(detection)
        
        return detections

class MockOCR:
    """Mock OCR engine for testing purposes"""
    
    def __init__(self):
        self.languages = ['en']
        
    def readtext(self, image: np.ndarray) -> List[tuple]:
        """
        Mock OCR - returns random license plate text
        """
        # Generate random license plate text
        plate_text = self._generate_plate_text()
        confidence = random.uniform(0.7, 0.95)
        
        # Return in EasyOCR format: (bbox, text, confidence)
        height, width = image.shape[:2]
        bbox = [[0, 0], [width, 0], [width, height], [0, height]]
        
        return [(bbox, plate_text, confidence)]
    
    def _generate_plate_text(self) -> str:
        """Generate random license plate text"""
        # Common license plate formats
        formats = [
            # US format: ABC-1234
            lambda: f"{''.join(random.choices(string.ascii_uppercase, k=3))}-{''.join(random.choices(string.digits, k=4))}",
            # US format: 123-ABC
            lambda: f"{''.join(random.choices(string.digits, k=3))}-{''.join(random.choices(string.ascii_uppercase, k=3))}",
            # UK format: AB12 CDE
            lambda: f"{''.join(random.choices(string.ascii_uppercase, k=2))}{''.join(random.choices(string.digits, k=2))} {''.join(random.choices(string.ascii_uppercase, k=3))}",
            # Simple format: ABC123
            lambda: f"{''.join(random.choices(string.ascii_uppercase, k=3))}{''.join(random.choices(string.digits, k=3))}",
        ]
        
        return random.choice(formats)()

class MockProcessor:
    """Mock processor that combines detection and OCR"""
    
    def __init__(self):
        self.detector = MockDetector()
        self.ocr = MockOCR()
        
    def process_image(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Process image and return detected license plates
        """
        results = []
        
        # Detect license plates
        detections = self.detector.detect_plates(image)
        
        for detection in detections:
            # Extract region of interest
            x_min, y_min, x_max, y_max = detection['bbox']
            roi = image[y_min:y_max, x_min:x_max]
            
            if roi.size > 0:
                # Perform OCR on the region
                ocr_results = self.ocr.readtext(roi)
                
                for bbox, text, confidence in ocr_results:
                    # Clean up the text
                    clean_text = self._clean_plate_text(text)
                    
                    if clean_text and len(clean_text) >= 4:  # Minimum plate length
                        result = {
                            'plate_number': clean_text,
                            'confidence': min(detection['confidence'], confidence),
                            'bbox': detection['bbox'],
                            'country': 'US',  # Default country
                            'processing_time': random.uniform(0.1, 0.5),
                            'model_version': 'mock-v1.0',
                            'detected_at': datetime.now().isoformat()
                        }
                        results.append(result)
        
        return results
    
    def _clean_plate_text(self, text: str) -> str:
        """Clean and validate license plate text"""
        # Remove spaces and special characters except hyphens
        cleaned = ''.join(c for c in text.upper() if c.isalnum() or c == '-')
        
        # Remove leading/trailing hyphens
        cleaned = cleaned.strip('-')
        
        return cleaned
