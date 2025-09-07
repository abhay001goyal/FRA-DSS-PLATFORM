from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class GeospatialData(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    type: str = Field(..., description="Type of geospatial data")
    geometry: Dict[str, Any] = Field(..., description="GeoJSON geometry")
    properties: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class SatelliteImage(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    image_id: str = Field(..., unique=True)
    source: str = Field(..., description="Satellite source (Landsat, Sentinel, etc.)")
    acquisition_date: datetime
    cloud_cover: float = Field(..., ge=0, le=100)
    resolution: float = Field(..., description="Spatial resolution in meters")
    bounds: Dict[str, float] = Field(..., description="Bounding box coordinates")
    file_path: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    processed: bool = Field(default=False)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class AIAnalysisResult(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    analysis_id: str = Field(..., unique=True)
    model_name: str
    input_data: Dict[str, Any]
    predictions: Dict[str, Any]
    confidence_scores: Dict[str, float]
    processing_time: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class CommunityProfile(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    community_id: str = Field(..., unique=True)
    name: str
    location: Dict[str, float] = Field(..., description="Latitude and longitude")
    population: int
    tribal_communities: List[str]
    economic_indicators: Dict[str, Any]
    infrastructure: Dict[str, Any]
    needs_assessment: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class LogEntry(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    level: str = Field(..., description="Log level (INFO, WARNING, ERROR)")
    message: str
    module: str
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}