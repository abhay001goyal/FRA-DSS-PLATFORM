from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import requests
import os
from datetime import datetime, timedelta
import json
from app.database import get_db, get_mongodb
from app.models.postgres_models import SatelliteAnalysis, FRAClaim
from app.models.mongodb_models import SatelliteImage
from app.core.security import get_current_user
from app.core.config import settings

router = APIRouter()

class SatelliteImageProcessor:
    def __init__(self):
        self.api_key = settings.SATELLITE_API_KEY
        
    def fetch_sentinel_images(self, bounds: Dict[str, float], start_date: str, end_date: str) -> List[Dict]:
        """Fetch Sentinel satellite images from Copernicus API"""
        # This is a simplified implementation
        # In production, you would use the actual Copernicus API
        return [
            {
                "image_id": f"sentinel_{datetime.now().timestamp()}",
                "source": "Sentinel-2",
                "acquisition_date": start_date,
                "cloud_cover": 5.2,
                "resolution": 10.0,
                "bounds": bounds,
                "file_path": f"satellite_images/sentinel_{datetime.now().timestamp()}.tif"
            }
        ]
    
    def fetch_landsat_images(self, bounds: Dict[str, float], start_date: str, end_date: str) -> List[Dict]:
        """Fetch Landsat satellite images"""
        # Simplified implementation
        return [
            {
                "image_id": f"landsat_{datetime.now().timestamp()}",
                "source": "Landsat-8",
                "acquisition_date": start_date,
                "cloud_cover": 3.1,
                "resolution": 30.0,
                "bounds": bounds,
                "file_path": f"satellite_images/landsat_{datetime.now().timestamp()}.tif"
            }
        ]

satellite_processor = SatelliteImageProcessor()

@router.post("/images/fetch")
async def fetch_satellite_images(
    bounds: Dict[str, float],
    start_date: str,
    end_date: str,
    sources: List[str] = ["sentinel", "landsat"],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetch satellite images for a given area and date range"""
    try:
        mongodb = get_mongodb()
        fetched_images = []
        
        for source in sources:
            if source.lower() == "sentinel":
                images = satellite_processor.fetch_sentinel_images(bounds, start_date, end_date)
            elif source.lower() == "landsat":
                images = satellite_processor.fetch_landsat_images(bounds, start_date, end_date)
            else:
                continue
            
            for image_data in images:
                # Save to MongoDB
                satellite_image = SatelliteImage(
                    image_id=image_data["image_id"],
                    source=image_data["source"],
                    acquisition_date=datetime.fromisoformat(image_data["acquisition_date"]),
                    cloud_cover=image_data["cloud_cover"],
                    resolution=image_data["resolution"],
                    bounds=image_data["bounds"],
                    file_path=image_data["file_path"],
                    metadata={"fetched_by": current_user["username"]}
                )
                
                mongodb.satellite_images.insert_one(satellite_image.dict())
                fetched_images.append(image_data)
        
        return {
            "message": f"Fetched {len(fetched_images)} satellite images",
            "images": fetched_images
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/images")
async def get_satellite_images(
    skip: int = 0,
    limit: int = 100,
    source: Optional[str] = None,
    min_cloud_cover: Optional[float] = None,
    max_cloud_cover: Optional[float] = None
):
    """Get satellite images from database"""
    mongodb = get_mongodb()
    query = {}
    
    if source:
        query["source"] = source
    if min_cloud_cover is not None:
        query["cloud_cover"] = {"$gte": min_cloud_cover}
    if max_cloud_cover is not None:
        query["cloud_cover"] = {"$lte": max_cloud_cover}
    
    images = list(mongodb.satellite_images.find(query).skip(skip).limit(limit))
    
    # Convert ObjectId to string
    for image in images:
        image["_id"] = str(image["_id"])
    
    return images

@router.post("/analysis/land-cover")
async def analyze_land_cover(
    image_id: str,
    fra_claim_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze land cover from satellite image"""
    try:
        mongodb = get_mongodb()
        
        # Get satellite image
        image = mongodb.satellite_images.find_one({"image_id": image_id})
        if not image:
            raise HTTPException(status_code=404, detail="Satellite image not found")
        
        # Simulate land cover analysis
        # In production, this would use actual AI models
        land_cover_analysis = {
            "forest": 45.2,
            "agriculture": 30.1,
            "water": 5.3,
            "urban": 8.7,
            "barren": 10.7
        }
        
        # Save analysis to PostgreSQL
        analysis = SatelliteAnalysis(
            fra_claim_id=fra_claim_id,
            image_date=image["acquisition_date"],
            image_source=image["source"],
            analysis_type="land_cover",
            confidence_score=0.85,
            analysis_results=land_cover_analysis,
            processed_image_path=image["file_path"]
        )
        
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        return {
            "analysis_id": analysis.id,
            "land_cover_analysis": land_cover_analysis,
            "confidence_score": 0.85
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analysis/change-detection")
async def analyze_change_detection(
    image_id_1: str,
    image_id_2: str,
    fra_claim_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze land cover changes between two satellite images"""
    try:
        mongodb = get_mongodb()
        
        # Get both satellite images
        image1 = mongodb.satellite_images.find_one({"image_id": image_id_1})
        image2 = mongodb.satellite_images.find_one({"image_id": image_id_2})
        
        if not image1 or not image2:
            raise HTTPException(status_code=404, detail="One or both satellite images not found")
        
        # Simulate change detection analysis
        change_analysis = {
            "deforestation": 2.3,  # hectares
            "afforestation": 1.1,  # hectares
            "agricultural_expansion": 0.8,  # hectares
            "urbanization": 0.2,  # hectares
            "no_change": 95.6  # percentage
        }
        
        # Save analysis to PostgreSQL
        analysis = SatelliteAnalysis(
            fra_claim_id=fra_claim_id,
            image_date=image2["acquisition_date"],
            image_source=f"{image1['source']} vs {image2['source']}",
            analysis_type="change_detection",
            confidence_score=0.78,
            analysis_results=change_analysis,
            processed_image_path=f"change_detection_{image_id_1}_{image_id_2}.tif"
        )
        
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        return {
            "analysis_id": analysis.id,
            "change_analysis": change_analysis,
            "confidence_score": 0.78
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analysis/encroachment")
async def analyze_encroachment(
    image_id: str,
    fra_claim_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze potential encroachment on FRA claim area"""
    try:
        # Get FRA claim
        fra_claim = db.query(FRAClaim).filter(FRAClaim.claim_id == fra_claim_id).first()
        if not fra_claim:
            raise HTTPException(status_code=404, detail="FRA claim not found")
        
        mongodb = get_mongodb()
        
        # Get satellite image
        image = mongodb.satellite_images.find_one({"image_id": image_id})
        if not image:
            raise HTTPException(status_code=404, detail="Satellite image not found")
        
        # Simulate encroachment analysis
        encroachment_analysis = {
            "encroachment_detected": True,
            "encroachment_area": 1.2,  # hectares
            "encroachment_percentage": 5.8,  # percentage of claim area
            "encroachment_type": "agricultural",
            "confidence_score": 0.82,
            "affected_areas": [
                {"type": "agricultural", "area": 0.8},
                {"type": "settlement", "area": 0.4}
            ]
        }
        
        # Save analysis to PostgreSQL
        analysis = SatelliteAnalysis(
            fra_claim_id=fra_claim.id,
            image_date=image["acquisition_date"],
            image_source=image["source"],
            analysis_type="encroachment",
            confidence_score=encroachment_analysis["confidence_score"],
            analysis_results=encroachment_analysis,
            processed_image_path=image["file_path"]
        )
        
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        return {
            "analysis_id": analysis.id,
            "encroachment_analysis": encroachment_analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analysis/{analysis_id}")
async def get_satellite_analysis(analysis_id: int, db: Session = Depends(get_db)):
    """Get satellite analysis results"""
    analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis

@router.get("/analysis/claim/{fra_claim_id}")
async def get_claim_analyses(fra_claim_id: str, db: Session = Depends(get_db)):
    """Get all satellite analyses for a specific FRA claim"""
    fra_claim = db.query(FRAClaim).filter(FRAClaim.claim_id == fra_claim_id).first()
    if not fra_claim:
        raise HTTPException(status_code=404, detail="FRA claim not found")
    
    analyses = db.query(SatelliteAnalysis).filter(
        SatelliteAnalysis.fra_claim_id == fra_claim.id
    ).all()
    
    return analyses