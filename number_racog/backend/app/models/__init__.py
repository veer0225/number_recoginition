"""
Database models for the ANPR system
"""

from .plate import Plate
from .user import User
from .processing_job import ProcessingJob

__all__ = ["Plate", "User", "ProcessingJob"]
