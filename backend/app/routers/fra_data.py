from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.schemas.fra_schemas import FRAClaimCreate, FRAClaimUpdate, FRAClaimResponse, FRAClaimSearch
from app.models.postgres_models import FRAClaim
from app.core.security import get_current_user
from geoalchemy2 import WKTElement
import json

router = APIRouter()

@router.post("/claims", response_model=FRAClaimResponse)
async def create_fra_claim(
    claim: FRAClaimCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if claim ID already exists
    existing_claim = db.query(FRAClaim).filter(FRAClaim.claim_id == claim.claim_id).first()
    if existing_claim:
        raise HTTPException(
            status_code=400,
            detail="Claim ID already exists"
        )
    
    # Convert GeoJSON to WKT for PostGIS
    geometry_wkt = None
    if claim.geometry:
        geometry_wkt = WKTElement(json.dumps(claim.geometry), srid=4326)
    
    db_claim = FRAClaim(
        claim_id=claim.claim_id,
        claimant_name=claim.claimant_name,
        claimant_type=claim.claimant_type,
        village=claim.village,
        district=claim.district,
        state=claim.state,
        claim_area=claim.claim_area,
        claim_type=claim.claim_type,
        geometry=geometry_wkt,
        supporting_documents=claim.supporting_documents,
        status="pending"
    )
    
    db.add(db_claim)
    db.commit()
    db.refresh(db_claim)
    
    return db_claim

@router.get("/claims", response_model=List[FRAClaimResponse])
async def get_fra_claims(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: FRAClaimSearch = Depends(),
    db: Session = Depends(get_db)
):
    query = db.query(FRAClaim)
    
    # Apply filters
    if search.state:
        query = query.filter(FRAClaim.state.ilike(f"%{search.state}%"))
    if search.district:
        query = query.filter(FRAClaim.district.ilike(f"%{search.district}%"))
    if search.village:
        query = query.filter(FRAClaim.village.ilike(f"%{search.village}%"))
    if search.status:
        query = query.filter(FRAClaim.status == search.status)
    if search.claim_type:
        query = query.filter(FRAClaim.claim_type == search.claim_type)
    if search.min_area:
        query = query.filter(FRAClaim.claim_area >= search.min_area)
    if search.max_area:
        query = query.filter(FRAClaim.claim_area <= search.max_area)
    
    claims = query.offset(skip).limit(limit).all()
    return claims

@router.get("/claims/{claim_id}", response_model=FRAClaimResponse)
async def get_fra_claim(claim_id: str, db: Session = Depends(get_db)):
    claim = db.query(FRAClaim).filter(FRAClaim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=404,
            detail="FRA claim not found"
        )
    return claim

@router.put("/claims/{claim_id}", response_model=FRAClaimResponse)
async def update_fra_claim(
    claim_id: str,
    claim_update: FRAClaimUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    claim = db.query(FRAClaim).filter(FRAClaim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=404,
            detail="FRA claim not found"
        )
    
    # Update fields
    if claim_update.status is not None:
        claim.status = claim_update.status
    if claim_update.decision_date is not None:
        claim.decision_date = claim_update.decision_date
    if claim_update.supporting_documents is not None:
        claim.supporting_documents = claim_update.supporting_documents
    
    db.commit()
    db.refresh(claim)
    return claim

@router.delete("/claims/{claim_id}")
async def delete_fra_claim(
    claim_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    claim = db.query(FRAClaim).filter(FRAClaim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=404,
            detail="FRA claim not found"
        )
    
    db.delete(claim)
    db.commit()
    return {"message": "FRA claim deleted successfully"}

@router.get("/claims/stats/summary")
async def get_claims_summary(db: Session = Depends(get_db)):
    total_claims = db.query(FRAClaim).count()
    pending_claims = db.query(FRAClaim).filter(FRAClaim.status == "pending").count()
    approved_claims = db.query(FRAClaim).filter(FRAClaim.status == "approved").count()
    rejected_claims = db.query(FRAClaim).filter(FRAClaim.status == "rejected").count()
    
    return {
        "total_claims": total_claims,
        "pending_claims": pending_claims,
        "approved_claims": approved_claims,
        "rejected_claims": rejected_claims
    }