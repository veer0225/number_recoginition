"""
OCR processing for license plate text recognition
"""

import cv2
import numpy as np
import easyocr
from typing import List, Tuple, Optional, Dict
import re
from loguru import logger
from app.core.config import settings


class OCRProcessor:
    """EasyOCR-based text recognition for license plates"""
    
    def __init__(self, languages: Optional[List[str]] = None):
        self.languages = languages or settings.OCR_LANGUAGES
        self.reader = None
        self._initialize_reader()
    
    def _initialize_reader(self):
        """Initialize EasyOCR reader"""
        try:
            self.reader = easyocr.Reader(self.languages, gpu=True)
            logger.info(f"Initialized EasyOCR with languages: {self.languages}")
        except Exception as e:
            logger.warning(f"Failed to initialize EasyOCR with GPU, falling back to CPU: {e}")
            try:
                self.reader = easyocr.Reader(self.languages, gpu=False)
                logger.info(f"Initialized EasyOCR with CPU for languages: {self.languages}")
            except Exception as e2:
                logger.error(f"Failed to initialize EasyOCR: {e2}")
                raise
    
    def preprocess_plate(self, plate_image: np.ndarray) -> np.ndarray:
        """
        Preprocess license plate image for better OCR
        
        Args:
            plate_image: Cropped license plate image
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        if len(plate_image.shape) == 3:
            gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY)
        else:
            gray = plate_image.copy()
        
        # Resize image for better OCR
        height, width = gray.shape
        if height < 50:
            scale_factor = 50 / height
            new_width = int(width * scale_factor)
            new_height = 50
            gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text(self, plate_image: np.ndarray) -> List[Dict]:
        """
        Extract text from license plate image
        
        Args:
            plate_image: Preprocessed license plate image
            
        Returns:
            List of detected text with confidence scores
        """
        try:
            if self.reader is None:
                raise ValueError("OCR reader not initialized")
            
            # Preprocess the image
            processed_image = self.preprocess_plate(plate_image)
            
            # Run OCR
            results = self.reader.readtext(processed_image)
            
            # Process results
            text_results = []
            for (bbox, text, confidence) in results:
                if confidence > 0.3:  # Filter low confidence results
                    text_results.append({
                        'text': text.strip(),
                        'confidence': confidence,
                        'bbox': bbox
                    })
            
            logger.info(f"OCR extracted {len(text_results)} text elements")
            return text_results
            
        except Exception as e:
            logger.error(f"Error in OCR text extraction: {e}")
            return []
    
    def clean_plate_text(self, text: str) -> str:
        """
        Clean and format license plate text
        
        Args:
            text: Raw OCR text
            
        Returns:
            Cleaned license plate text
        """
        # Remove special characters and normalize
        cleaned = re.sub(r'[^A-Z0-9\s]', '', text.upper())
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', '', cleaned)
        
        # Common OCR corrections
        corrections = {
            'O': '0',  # Letter O to number 0
            'I': '1',  # Letter I to number 1
            'S': '5',  # Letter S to number 5
            'B': '8',  # Letter B to number 8
            'G': '6',  # Letter G to number 6
            'Z': '2',  # Letter Z to number 2
        }
        
        # Apply corrections for common misrecognitions
        for wrong, correct in corrections.items():
            # Only replace if it makes sense in context
            if len(cleaned) > 2:
                # Replace in the middle of the string (likely numbers)
                cleaned = re.sub(f'(?<=[0-9]){wrong}(?=[0-9])', correct, cleaned)
                # Replace at the end (likely numbers)
                cleaned = re.sub(f'{wrong}(?=[0-9])', correct, cleaned)
        
        return cleaned
    
    def validate_plate_format(self, text: str, country: str = "US") -> bool:
        """
        Validate license plate format based on country
        
        Args:
            text: License plate text
            country: Country code for format validation
            
        Returns:
            True if format is valid
        """
        if not text or len(text) < 3:
            return False
        
        # US license plate patterns (simplified)
        if country.upper() == "US":
            # Common US patterns: ABC123, 1ABC234, AB123C, etc.
            patterns = [
                r'^[A-Z]{3}[0-9]{3}$',  # ABC123
                r'^[0-9]{1}[A-Z]{3}[0-9]{3}$',  # 1ABC234
                r'^[A-Z]{2}[0-9]{3}[A-Z]{1}$',  # AB123C
                r'^[A-Z]{1}[0-9]{3}[A-Z]{3}$',  # A123BCD
                r'^[0-9]{3}[A-Z]{3}$',  # 123ABC
            ]
            
            for pattern in patterns:
                if re.match(pattern, text):
                    return True
        
        # Generic validation for other countries
        return len(text) >= 3 and len(text) <= 10
    
    def process_plate(self, plate_image: np.ndarray) -> Dict:
        """
        Complete OCR processing of a license plate
        
        Args:
            plate_image: License plate image
            
        Returns:
            Dictionary with extracted text and metadata
        """
        # Extract text from image
        text_results = self.extract_text(plate_image)
        
        if not text_results:
            return {
                'text': '',
                'confidence': 0.0,
                'is_valid': False,
                'raw_results': []
            }
        
        # Combine all text results
        combined_text = ''.join([result['text'] for result in text_results])
        avg_confidence = np.mean([result['confidence'] for result in text_results])
        
        # Clean the text
        cleaned_text = self.clean_plate_text(combined_text)
        
        # Validate format
        is_valid = self.validate_plate_format(cleaned_text)
        
        return {
            'text': cleaned_text,
            'confidence': float(avg_confidence),
            'is_valid': is_valid,
            'raw_results': text_results,
            'original_text': combined_text
        }
