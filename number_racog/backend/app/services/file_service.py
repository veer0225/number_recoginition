"""
File handling service for uploads and processing
"""

import os
import uuid
import aiofiles
from typing import List
from pathlib import Path
from fastapi import UploadFile
from loguru import logger
from app.core.config import settings


class FileService:
    """Service for handling file operations"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    def is_valid_image(self, file: UploadFile) -> bool:
        """Check if uploaded file is a valid image"""
        if not file.content_type:
            return False
        
        valid_types = [
            "image/jpeg", "image/jpg", "image/png", 
            "image/bmp", "image/tiff", "image/webp"
        ]
        
        return file.content_type in valid_types
    
    def is_valid_video(self, file: UploadFile) -> bool:
        """Check if uploaded file is a valid video"""
        if not file.content_type:
            return False
        
        valid_types = [
            "video/mp4", "video/avi", "video/mov", 
            "video/wmv", "video/flv", "video/webm"
        ]
        
        return file.content_type in valid_types
    
    def is_valid_file(self, file: UploadFile) -> bool:
        """Check if uploaded file is valid (image or video)"""
        return self.is_valid_image(file) or self.is_valid_video(file)
    
    def get_file_extension(self, filename: str) -> str:
        """Get file extension from filename"""
        return Path(filename).suffix.lower()
    
    def generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename to avoid conflicts"""
        extension = self.get_file_extension(original_filename)
        unique_id = str(uuid.uuid4())
        return f"{unique_id}{extension}"
    
    async def save_upload_file(self, file: UploadFile) -> str:
        """Save uploaded file to disk"""
        try:
            # Generate unique filename
            filename = self.generate_unique_filename(file.filename)
            file_path = self.upload_dir / filename
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            logger.info(f"Saved uploaded file: {filename}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Error saving uploaded file: {e}")
            raise
    
    def cleanup_file(self, file_path: str):
        """Remove file from disk"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {e}")
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes"""
        try:
            return os.path.getsize(file_path)
        except Exception:
            return 0
    
    def is_file_too_large(self, file_path: str) -> bool:
        """Check if file exceeds maximum size limit"""
        file_size = self.get_file_size(file_path)
        return file_size > settings.MAX_FILE_SIZE
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions"""
        return settings.ALLOWED_EXTENSIONS
    
    def validate_file_size(self, file: UploadFile) -> bool:
        """Validate file size before saving"""
        # Note: This is a basic check. For production, you might want to
        # implement more sophisticated size validation
        return True  # Will be validated after saving
    
    async def save_multiple_files(self, files: List[UploadFile]) -> List[str]:
        """Save multiple uploaded files"""
        file_paths = []
        
        for file in files:
            if self.is_valid_file(file):
                file_path = await self.save_upload_file(file)
                file_paths.append(file_path)
            else:
                logger.warning(f"Skipping invalid file: {file.filename}")
        
        return file_paths
    
    def cleanup_multiple_files(self, file_paths: List[str]):
        """Clean up multiple files"""
        for file_path in file_paths:
            self.cleanup_file(file_path)
    
    def get_upload_stats(self) -> dict:
        """Get upload directory statistics"""
        try:
            total_files = len(list(self.upload_dir.glob("*")))
            total_size = sum(
                f.stat().st_size for f in self.upload_dir.glob("*") if f.is_file()
            )
            
            return {
                "total_files": total_files,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "upload_directory": str(self.upload_dir)
            }
        except Exception as e:
            logger.error(f"Error getting upload stats: {e}")
            return {
                "total_files": 0,
                "total_size_bytes": 0,
                "total_size_mb": 0,
                "upload_directory": str(self.upload_dir)
            }
