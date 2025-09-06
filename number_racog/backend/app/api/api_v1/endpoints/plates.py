"""
Plates endpoints for managing detected license plates
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, func
from loguru import logger

from app.core.database import get_db
from app.models.plate import Plate
from app.schemas.plate import PlateResponse, PlateUpdate, PlateStats
from app.services.plate_service import PlateService

router = APIRouter()
plate_service = PlateService()


@router.get("/", response_model=List[PlateResponse])
async def get_plates(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    country: Optional[str] = Query(None),
    min_confidence: Optional[float] = Query(None, ge=0.0, le=1.0),
    source_type: Optional[str] = Query(None),
    verified_only: bool = Query(False),
    db: Session = Depends(get_db)
):
    """
    Get list of detected license plates with filtering options
    """
    try:
        plates = plate_service.get_plates(
            db=db,
            skip=skip,
            limit=limit,
            search=search,
            country=country,
            min_confidence=min_confidence,
            source_type=source_type,
            verified_only=verified_only
        )
        
        return [PlateResponse.from_orm(plate) for plate in plates]
        
    except Exception as e:
        logger.error(f"Error getting plates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{plate_id}", response_model=PlateResponse)
async def get_plate(plate_id: int, db: Session = Depends(get_db)):
    """
    Get a specific license plate by ID
    """
    try:
        plate = plate_service.get_plate_by_id(db, plate_id)
        if not plate:
            raise HTTPException(status_code=404, detail="Plate not found")
        
        return PlateResponse.from_orm(plate)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting plate {plate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{plate_id}", response_model=PlateResponse)
async def update_plate(
    plate_id: int,
    plate_update: PlateUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a license plate record
    """
    try:
        plate = plate_service.get_plate_by_id(db, plate_id)
        if not plate:
            raise HTTPException(status_code=404, detail="Plate not found")
        
        updated_plate = plate_service.update_plate(db, plate, plate_update)
        
        return PlateResponse.from_orm(updated_plate)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating plate {plate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{plate_id}")
async def delete_plate(plate_id: int, db: Session = Depends(get_db)):
    """
    Delete a license plate record
    """
    try:
        plate = plate_service.get_plate_by_id(db, plate_id)
        if not plate:
            raise HTTPException(status_code=404, detail="Plate not found")
        
        plate_service.delete_plate(db, plate)
        
        return {"message": "Plate deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting plate {plate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/overview", response_model=PlateStats)
async def get_plate_stats(db: Session = Depends(get_db)):
    """
    Get overview statistics for detected plates
    """
    try:
        stats = plate_service.get_plate_stats(db)
        return stats
        
    except Exception as e:
        logger.error(f"Error getting plate stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/{plate_number}")
async def search_plate(plate_number: str, db: Session = Depends(get_db)):
    """
    Search for a specific license plate number
    """
    try:
        plates = plate_service.search_plate_number(db, plate_number)
        
        return {
            "plate_number": plate_number,
            "count": len(plates),
            "plates": [PlateResponse.from_orm(plate) for plate in plates]
        }
        
    except Exception as e:
        logger.error(f"Error searching for plate {plate_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{plate_id}/verify")
async def verify_plate(plate_id: int, db: Session = Depends(get_db)):
    """
    Mark a license plate as verified
    """
    try:
        plate = plate_service.get_plate_by_id(db, plate_id)
        if not plate:
            raise HTTPException(status_code=404, detail="Plate not found")
        
        plate.is_verified = True
        db.commit()
        db.refresh(plate)
        
        return {"message": "Plate verified successfully", "plate": PlateResponse.from_orm(plate)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying plate {plate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{plate_id}/blacklist")
async def blacklist_plate(plate_id: int, db: Session = Depends(get_db)):
    """
    Mark a license plate as blacklisted
    """
    try:
        plate = plate_service.get_plate_by_id(db, plate_id)
        if not plate:
            raise HTTPException(status_code=404, detail="Plate not found")
        
        plate.is_blacklisted = True
        db.commit()
        db.refresh(plate)
        
        return {"message": "Plate blacklisted successfully", "plate": PlateResponse.from_orm(plate)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error blacklisting plate {plate_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/csv")
async def export_plates_csv(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Export plates data to CSV format
    """
    try:
        csv_data = plate_service.export_to_csv(db, start_date, end_date)
        
        return {
            "message": "CSV export completed",
            "data": csv_data,
            "format": "csv"
        }
        
    except Exception as e:
        logger.error(f"Error exporting plates to CSV: {e}")
        raise HTTPException(status_code=500, detail=str(e))
