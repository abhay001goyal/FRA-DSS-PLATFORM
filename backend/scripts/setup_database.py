#!/usr/bin/env python3
"""
Database setup script for FRA Atlas & WebGIS DSS
This script initializes the database with sample data
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the parent directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import get_db, get_mongodb, init_db
from app.models.postgres_models import User, GovernmentScheme, FRAClaim
from app.core.security import get_password_hash
from sqlalchemy.orm import Session

def create_sample_data():
    """Create sample data for testing"""
    
    # Get database session
    db = next(get_db())
    
    try:
        # Create sample users
        admin_user = User(
            username="admin",
            email="admin@fra-atlas.com",
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        )
        
        analyst_user = User(
            username="analyst",
            email="analyst@fra-atlas.com",
            hashed_password=get_password_hash("analyst123"),
            full_name="Data Analyst",
            role="analyst",
            is_active=True
        )
        
        # Check if users already exist
        if not db.query(User).filter(User.username == "admin").first():
            db.add(admin_user)
        if not db.query(User).filter(User.username == "analyst").first():
            db.add(analyst_user)
        
        # Create sample government schemes
        sample_schemes = [
            {
                "scheme_name": "Pradhan Mantri Awas Yojana (Gramin)",
                "scheme_code": "PMAY-G",
                "department": "Ministry of Rural Development",
                "description": "Housing scheme for rural areas",
                "eligibility_criteria": {
                    "income_limit": "Below poverty line",
                    "location": "Rural areas",
                    "land_ownership": "Required"
                },
                "benefits": {
                    "financial_assistance": "Rs. 1.2 lakh",
                    "additional_assistance": "Rs. 12,000 for toilets"
                },
                "application_process": "Apply through Gram Panchayat",
                "contact_info": {
                    "phone": "1800-11-6446",
                    "email": "pmayg@gov.in"
                }
            },
            {
                "scheme_name": "Pradhan Mantri Kisan Samman Nidhi",
                "scheme_code": "PM-KISAN",
                "department": "Ministry of Agriculture",
                "description": "Direct income support for farmers",
                "eligibility_criteria": {
                    "land_ownership": "Required",
                    "land_size": "Any size",
                    "exclusions": ["Government employees", "Income tax payers"]
                },
                "benefits": {
                    "annual_income": "Rs. 6,000",
                    "payment_frequency": "3 installments of Rs. 2,000"
                },
                "application_process": "Online registration through PM-KISAN portal",
                "contact_info": {
                    "phone": "1800-180-1551",
                    "website": "https://pmkisan.gov.in"
                }
            },
            {
                "scheme_name": "Mahatma Gandhi National Rural Employment Guarantee Act",
                "scheme_code": "MGNREGA",
                "department": "Ministry of Rural Development",
                "description": "Guaranteed employment for rural households",
                "eligibility_criteria": {
                    "location": "Rural areas",
                    "age": "18-65 years",
                    "household_registration": "Required"
                },
                "benefits": {
                    "guaranteed_employment": "100 days per year",
                    "wage_rate": "State-specific minimum wage"
                },
                "application_process": "Apply at Gram Panchayat",
                "contact_info": {
                    "phone": "1800-345-0018",
                    "website": "https://nrega.nic.in"
                }
            },
            {
                "scheme_name": "Pradhan Mantri Fasal Bima Yojana",
                "scheme_code": "PMFBY",
                "department": "Ministry of Agriculture",
                "description": "Crop insurance scheme",
                "eligibility_criteria": {
                    "crop_type": "Food crops, oilseeds, commercial crops",
                    "season": "Kharif and Rabi",
                    "land_ownership": "Required"
                },
                "benefits": {
                    "premium_subsidy": "Up to 90% for small farmers",
                    "coverage": "Yield loss, prevented sowing, post-harvest losses"
                },
                "application_process": "Apply through insurance companies",
                "contact_info": {
                    "phone": "1800-180-1551",
                    "website": "https://pmfby.gov.in"
                }
            },
            {
                "scheme_name": "Deendayal Antyodaya Yojana - National Rural Livelihoods Mission",
                "scheme_code": "DAY-NRLM",
                "department": "Ministry of Rural Development",
                "description": "Poverty alleviation through self-employment",
                "eligibility_criteria": {
                    "target_group": "Rural poor families",
                    "focus": "Women, SC/ST, disabled",
                    "location": "Rural areas"
                },
                "benefits": {
                    "skill_training": "Free training programs",
                    "financial_support": "Credit linkage and subsidies",
                    "livelihood_support": "Income generation activities"
                },
                "application_process": "Contact Village Level Federation",
                "contact_info": {
                    "phone": "011-2307-2000",
                    "website": "https://aajeevika.gov.in"
                }
            }
        ]
        
        for scheme_data in sample_schemes:
            existing_scheme = db.query(GovernmentScheme).filter(
                GovernmentScheme.scheme_code == scheme_data["scheme_code"]
            ).first()
            
            if not existing_scheme:
                scheme = GovernmentScheme(**scheme_data)
                db.add(scheme)
        
        # Create sample FRA claims
        sample_claims = [
            {
                "claim_id": "FRA-2024-001",
                "claimant_name": "Ram Singh",
                "claimant_type": "individual",
                "village": "Bicholim",
                "district": "North Goa",
                "state": "Goa",
                "claim_area": 2.5,
                "claim_type": "individual",
                "status": "approved"
            },
            {
                "claim_id": "FRA-2024-002",
                "claimant_name": "Sita Devi",
                "claimant_type": "individual",
                "village": "Ponda",
                "district": "South Goa",
                "state": "Goa",
                "claim_area": 1.8,
                "claim_type": "individual",
                "status": "pending"
            },
            {
                "claim_id": "FRA-2024-003",
                "claimant_name": "Tribal Community of Valpoi",
                "claimant_type": "community",
                "village": "Valpoi",
                "district": "North Goa",
                "state": "Goa",
                "claim_area": 15.2,
                "claim_type": "community",
                "status": "under_review"
            }
        ]
        
        for claim_data in sample_claims:
            existing_claim = db.query(FRAClaim).filter(
                FRAClaim.claim_id == claim_data["claim_id"]
            ).first()
            
            if not existing_claim:
                claim = FRAClaim(**claim_data)
                db.add(claim)
        
        db.commit()
        print("✅ Sample data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating sample data: {e}")
        raise
    finally:
        db.close()

def setup_mongodb():
    """Setup MongoDB with sample data"""
    try:
        mongodb = get_mongodb()
        
        # Create sample satellite image
        sample_image = {
            "image_id": "sentinel_sample_001",
            "source": "Sentinel-2",
            "acquisition_date": datetime.utcnow(),
            "cloud_cover": 5.2,
            "resolution": 10.0,
            "bounds": {
                "min_lon": 73.5,
                "min_lat": 15.2,
                "max_lon": 74.5,
                "max_lat": 16.2
            },
            "file_path": "satellite_images/sentinel_sample_001.tif",
            "metadata": {
                "band_count": 13,
                "processing_level": "L2A"
            },
            "processed": False
        }
        
        # Check if image already exists
        if not mongodb.satellite_images.find_one({"image_id": "sentinel_sample_001"}):
            mongodb.satellite_images.insert_one(sample_image)
        
        # Create sample community profile
        sample_community = {
            "community_id": "goa_tribal_001",
            "name": "Tribal Community of North Goa",
            "location": {"latitude": 15.5, "longitude": 74.0},
            "population": 2500,
            "tribal_communities": ["Gowda", "Kunbi", "Velip"],
            "economic_indicators": {
                "primary_occupation": "agriculture",
                "average_income": 25000,
                "poverty_rate": 35.2
            },
            "infrastructure": {
                "schools": 3,
                "health_centers": 1,
                "roads": "kutcha",
                "electricity": "partial"
            },
            "needs_assessment": {
                "priority_needs": ["housing", "education", "healthcare"],
                "development_goals": ["livelihood", "infrastructure", "preservation"]
            }
        }
        
        # Check if community already exists
        if not mongodb.community_profiles.find_one({"community_id": "goa_tribal_001"}):
            mongodb.community_profiles.insert_one(sample_community)
        
        print("✅ MongoDB sample data created successfully!")
        
    except Exception as e:
        print(f"❌ Error setting up MongoDB: {e}")
        raise

async def main():
    """Main setup function"""
    print("🚀 Setting up FRA Atlas & WebGIS DSS Database...")
    
    try:
        # Initialize database
        await init_db()
        print("✅ Database initialized successfully!")
        
        # Create sample data
        create_sample_data()
        setup_mongodb()
        
        print("\n🎉 Database setup completed successfully!")
        print("\n📋 Sample credentials:")
        print("   Admin: username=admin, password=admin123")
        print("   Analyst: username=analyst, password=analyst123")
        print("\n🌐 API Documentation: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())