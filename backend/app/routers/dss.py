from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime
from app.database import get_db, get_mongodb
from app.models.postgres_models import (
    FRAClaim, GovernmentScheme, DSSRecommendation, 
    SatelliteAnalysis, User
)
from app.models.mongodb_models import CommunityProfile
from app.core.security import get_current_user

router = APIRouter()

class RecommendationEngine:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.scheme_vectors = None
        self.scheme_descriptions = []
        
    def prepare_scheme_data(self, schemes: List[GovernmentScheme]):
        """Prepare scheme data for similarity calculation"""
        self.scheme_descriptions = []
        for scheme in schemes:
            # Combine scheme name, description, and benefits for better matching
            combined_text = f"{scheme.scheme_name} {scheme.description} {str(scheme.benefits)}"
            self.scheme_descriptions.append(combined_text)
        
        if self.scheme_descriptions:
            self.scheme_vectors = self.vectorizer.fit_transform(self.scheme_descriptions)
    
    def calculate_similarity(self, claim_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Calculate similarity between claim profile and government schemes"""
        if not self.scheme_vectors or not self.scheme_descriptions:
            return []
        
        # Create profile text for similarity calculation
        profile_text = f"{claim_profile.get('claim_type', '')} {claim_profile.get('claimant_type', '')} "
        profile_text += f"{claim_profile.get('village', '')} {claim_profile.get('district', '')} "
        profile_text += f"{claim_profile.get('state', '')} {str(claim_profile.get('needs', []))}"
        
        profile_vector = self.vectorizer.transform([profile_text])
        similarities = cosine_similarity(profile_vector, self.scheme_vectors)[0]
        
        # Create recommendations with scores
        recommendations = []
        for i, similarity in enumerate(similarities):
            recommendations.append({
                "scheme_index": i,
                "similarity_score": float(similarity),
                "recommendation_score": float(similarity * 100)  # Convert to percentage
            })
        
        # Sort by recommendation score
        recommendations.sort(key=lambda x: x["recommendation_score"], reverse=True)
        return recommendations

recommendation_engine = RecommendationEngine()

@router.post("/recommendations/generate")
async def generate_recommendations(
    fra_claim_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate government scheme recommendations for a FRA claim"""
    try:
        # Get FRA claim
        fra_claim = db.query(FRAClaim).filter(FRAClaim.claim_id == fra_claim_id).first()
        if not fra_claim:
            raise HTTPException(status_code=404, detail="FRA claim not found")
        
        # Get all active government schemes
        schemes = db.query(GovernmentScheme).filter(GovernmentScheme.is_active == True).all()
        if not schemes:
            raise HTTPException(status_code=404, detail="No government schemes found")
        
        # Prepare recommendation engine
        recommendation_engine.prepare_scheme_data(schemes)
        
        # Create claim profile
        claim_profile = {
            "claim_type": fra_claim.claim_type,
            "claimant_type": fra_claim.claimant_type,
            "village": fra_claim.village,
            "district": fra_claim.district,
            "state": fra_claim.state,
            "claim_area": fra_claim.claim_area,
            "needs": await _assess_community_needs(fra_claim, db)
        }
        
        # Get satellite analysis for additional context
        satellite_analyses = db.query(SatelliteAnalysis).filter(
            SatelliteAnalysis.fra_claim_id == fra_claim.id
        ).all()
        
        if satellite_analyses:
            latest_analysis = max(satellite_analyses, key=lambda x: x.created_at)
            claim_profile["land_cover"] = latest_analysis.analysis_results
        
        # Calculate recommendations
        recommendations = recommendation_engine.calculate_similarity(claim_profile)
        
        # Save recommendations to database
        saved_recommendations = []
        for rec in recommendations[:10]:  # Top 10 recommendations
            scheme = schemes[rec["scheme_index"]]
            
            # Check if recommendation already exists
            existing_rec = db.query(DSSRecommendation).filter(
                DSSRecommendation.fra_claim_id == fra_claim.id,
                DSSRecommendation.scheme_id == scheme.id
            ).first()
            
            if not existing_rec:
                dss_rec = DSSRecommendation(
                    fra_claim_id=fra_claim.id,
                    scheme_id=scheme.id,
                    recommendation_score=rec["recommendation_score"],
                    reasoning=f"Recommended based on similarity score of {rec['similarity_score']:.3f}"
                )
                db.add(dss_rec)
                saved_recommendations.append(dss_rec)
        
        db.commit()
        
        # Return formatted recommendations
        result_recommendations = []
        for rec in recommendations[:10]:
            scheme = schemes[rec["scheme_index"]]
            result_recommendations.append({
                "scheme": {
                    "id": scheme.id,
                    "name": scheme.scheme_name,
                    "code": scheme.scheme_code,
                    "department": scheme.department,
                    "description": scheme.description,
                    "benefits": scheme.benefits,
                    "eligibility_criteria": scheme.eligibility_criteria
                },
                "recommendation_score": rec["recommendation_score"],
                "reasoning": f"Recommended based on similarity score of {rec['similarity_score']:.3f}"
            })
        
        return {
            "fra_claim_id": fra_claim_id,
            "recommendations": result_recommendations,
            "total_schemes_analyzed": len(schemes)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def _assess_community_needs(fra_claim: FRAClaim, db: Session) -> List[str]:
    """Assess community needs based on FRA claim data"""
    needs = []
    
    # Basic needs based on claim type
    if fra_claim.claim_type == "individual":
        needs.extend(["livelihood_support", "land_rights", "agricultural_support"])
    elif fra_claim.claim_type == "community":
        needs.extend(["community_development", "infrastructure", "collective_rights"])
    elif fra_claim.claim_type == "habitat":
        needs.extend(["habitat_protection", "conservation", "traditional_rights"])
    
    # Area-based needs
    if fra_claim.claim_area > 10:
        needs.append("large_area_management")
    elif fra_claim.claim_area < 1:
        needs.append("small_landholder_support")
    
    # Location-based needs (simplified)
    if "tribal" in fra_claim.claimant_type.lower():
        needs.extend(["tribal_welfare", "cultural_preservation"])
    
    return list(set(needs))  # Remove duplicates

@router.get("/recommendations/{fra_claim_id}")
async def get_recommendations(
    fra_claim_id: str,
    db: Session = Depends(get_db)
):
    """Get existing recommendations for a FRA claim"""
    fra_claim = db.query(FRAClaim).filter(FRAClaim.claim_id == fra_claim_id).first()
    if not fra_claim:
        raise HTTPException(status_code=404, detail="FRA claim not found")
    
    recommendations = db.query(DSSRecommendation).filter(
        DSSRecommendation.fra_claim_id == fra_claim.id
    ).order_by(DSSRecommendation.recommendation_score.desc()).all()
    
    result = []
    for rec in recommendations:
        result.append({
            "id": rec.id,
            "scheme": {
                "id": rec.scheme.id,
                "name": rec.scheme.scheme_name,
                "code": rec.scheme.scheme_code,
                "department": rec.scheme.department,
                "description": rec.scheme.description,
                "benefits": rec.scheme.benefits,
                "eligibility_criteria": rec.scheme.eligibility_criteria,
                "application_process": rec.scheme.application_process,
                "contact_info": rec.scheme.contact_info
            },
            "recommendation_score": rec.recommendation_score,
            "reasoning": rec.reasoning,
            "created_at": rec.created_at
        })
    
    return {
        "fra_claim_id": fra_claim_id,
        "recommendations": result
    }

@router.post("/schemes")
async def create_government_scheme(
    scheme_data: Dict[str, Any],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new government scheme"""
    try:
        scheme = GovernmentScheme(
            scheme_name=scheme_data["scheme_name"],
            scheme_code=scheme_data["scheme_code"],
            department=scheme_data["department"],
            description=scheme_data["description"],
            eligibility_criteria=scheme_data.get("eligibility_criteria", {}),
            benefits=scheme_data.get("benefits", {}),
            application_process=scheme_data.get("application_process", ""),
            contact_info=scheme_data.get("contact_info", {})
        )
        
        db.add(scheme)
        db.commit()
        db.refresh(scheme)
        
        return {
            "message": "Government scheme created successfully",
            "scheme_id": scheme.id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/schemes")
async def get_government_schemes(
    department: Optional[str] = None,
    is_active: bool = True,
    db: Session = Depends(get_db)
):
    """Get government schemes"""
    query = db.query(GovernmentScheme)
    
    if department:
        query = query.filter(GovernmentScheme.department.ilike(f"%{department}%"))
    if is_active is not None:
        query = query.filter(GovernmentScheme.is_active == is_active)
    
    schemes = query.all()
    return schemes

@router.get("/schemes/{scheme_id}")
async def get_government_scheme(scheme_id: int, db: Session = Depends(get_db)):
    """Get a specific government scheme"""
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Government scheme not found")
    return scheme

@router.get("/analytics/recommendations")
async def get_recommendation_analytics(db: Session = Depends(get_db)):
    """Get analytics about recommendations"""
    total_recommendations = db.query(DSSRecommendation).count()
    avg_score = db.query(DSSRecommendation).with_entities(
        db.func.avg(DSSRecommendation.recommendation_score)
    ).scalar() or 0
    
    # Top recommended schemes
    top_schemes = db.query(
        GovernmentScheme.scheme_name,
        db.func.count(DSSRecommendation.id).label('recommendation_count')
    ).join(DSSRecommendation).group_by(GovernmentScheme.id).order_by(
        db.func.count(DSSRecommendation.id).desc()
    ).limit(10).all()
    
    return {
        "total_recommendations": total_recommendations,
        "average_recommendation_score": float(avg_score),
        "top_recommended_schemes": [
            {"scheme_name": scheme[0], "recommendation_count": scheme[1]}
            for scheme in top_schemes
        ]
    }