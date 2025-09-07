from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from app.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="user")  # user, admin, analyst
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    fra_claims = relationship("FRAClaim", back_populates="user")

class FRAClaim(Base):
    __tablename__ = "fra_claims"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True)
    claimant_name = Column(String)
    claimant_type = Column(String)  # individual, community
    village = Column(String)
    district = Column(String)
    state = Column(String)
    claim_area = Column(Float)  # in hectares
    claim_type = Column(String)  # individual, community, habitat
    status = Column(String)  # pending, approved, rejected, under_review
    submission_date = Column(DateTime)
    decision_date = Column(DateTime)
    geometry = Column(Geometry('POLYGON', srid=4326))
    supporting_documents = Column(JSON)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    user = relationship("User", back_populates="fra_claims")
    satellite_analysis = relationship("SatelliteAnalysis", back_populates="fra_claim")

class SatelliteAnalysis(Base):
    __tablename__ = "satellite_analysis"
    
    id = Column(Integer, primary_key=True, index=True)
    fra_claim_id = Column(Integer, ForeignKey("fra_claims.id"))
    image_date = Column(DateTime)
    image_source = Column(String)  # Landsat, Sentinel, etc.
    analysis_type = Column(String)  # land_cover, change_detection, encroachment
    confidence_score = Column(Float)
    analysis_results = Column(JSON)
    processed_image_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    fra_claim = relationship("FRAClaim", back_populates="satellite_analysis")

class GovernmentScheme(Base):
    __tablename__ = "government_schemes"
    
    id = Column(Integer, primary_key=True, index=True)
    scheme_name = Column(String)
    scheme_code = Column(String, unique=True)
    department = Column(String)
    description = Column(Text)
    eligibility_criteria = Column(JSON)
    benefits = Column(JSON)
    application_process = Column(Text)
    contact_info = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DSSRecommendation(Base):
    __tablename__ = "dss_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    fra_claim_id = Column(Integer, ForeignKey("fra_claims.id"))
    scheme_id = Column(Integer, ForeignKey("government_schemes.id"))
    recommendation_score = Column(Float)
    reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    fra_claim = relationship("FRAClaim")
    scheme = relationship("GovernmentScheme")

class AIModel(Base):
    __tablename__ = "ai_models"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String)
    model_type = Column(String)  # classification, regression, clustering
    version = Column(String)
    model_path = Column(String)
    accuracy_score = Column(Float)
    training_data_size = Column(Integer)
    last_trained = Column(DateTime)
    is_active = Column(Boolean, default=True)
    parameters = Column(JSON)