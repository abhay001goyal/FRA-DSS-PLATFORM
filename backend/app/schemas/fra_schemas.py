from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from geoalchemy2 import Geometry

class FRAClaimCreate(BaseModel):
    claim_id: str
    claimant_name: str
    claimant_type: str
    village: str
    district: str
    state: str
    claim_area: float
    claim_type: str
    geometry: Dict[str, Any]  # GeoJSON format
    supporting_documents: Optional[Dict[str, Any]] = None

class FRAClaimUpdate(BaseModel):
    status: Optional[str] = None
    decision_date: Optional[datetime] = None
    supporting_documents: Optional[Dict[str, Any]] = None

class FRAClaimResponse(BaseModel):
    id: int
    claim_id: str
    claimant_name: str
    claimant_type: str
    village: str
    district: str
    state: str
    claim_area: float
    claim_type: str
    status: str
    submission_date: Optional[datetime]
    decision_date: Optional[datetime]
    geometry: Dict[str, Any]
    supporting_documents: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True

class FRAClaimSearch(BaseModel):
    state: Optional[str] = None
    district: Optional[str] = None
    village: Optional[str] = None
    status: Optional[str] = None
    claim_type: Optional[str] = None
    min_area: Optional[float] = None
    max_area: Optional[float] = None