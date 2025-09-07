from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import pandas as pd
import json
from datetime import datetime
from app.database import get_db, get_mongodb
from app.models.postgres_models import User, FRAClaim, GovernmentScheme, AIModel
from app.core.security import get_current_user

router = APIRouter()

@router.get("/dashboard/stats")
async def get_admin_dashboard_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive dashboard statistics for admin"""
    try:
        # User statistics
        total_users = db.query(User).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        
        # FRA claim statistics
        total_claims = db.query(FRAClaim).count()
        pending_claims = db.query(FRAClaim).filter(FRAClaim.status == "pending").count()
        approved_claims = db.query(FRAClaim).filter(FRAClaim.status == "approved").count()
        rejected_claims = db.query(FRAClaim).filter(FRAClaim.status == "rejected").count()
        
        # Government schemes
        total_schemes = db.query(GovernmentScheme).count()
        active_schemes = db.query(GovernmentScheme).filter(GovernmentScheme.is_active == True).count()
        
        # AI models
        total_models = db.query(AIModel).count()
        active_models = db.query(AIModel).filter(AIModel.is_active == True).count()
        
        # State-wise claim distribution
        state_stats = db.query(
            FRAClaim.state,
            db.func.count(FRAClaim.id).label('claim_count')
        ).group_by(FRAClaim.state).all()
        
        # Recent activity (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_claims = db.query(FRAClaim).filter(
            FRAClaim.submission_date >= thirty_days_ago
        ).count()
        
        return {
            "users": {
                "total": total_users,
                "active": active_users
            },
            "fra_claims": {
                "total": total_claims,
                "pending": pending_claims,
                "approved": approved_claims,
                "rejected": rejected_claims,
                "recent_30_days": recent_claims
            },
            "government_schemes": {
                "total": total_schemes,
                "active": active_schemes
            },
            "ai_models": {
                "total": total_models,
                "active": active_models
            },
            "state_distribution": [
                {"state": stat[0], "claim_count": stat[1]}
                for stat in state_stats
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/data/import/fra-claims")
async def import_fra_claims(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Import FRA claims from CSV/Excel file"""
    try:
        if not file.filename.endswith(('.csv', '.xlsx')):
            raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
        
        # Read file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file.file)
        else:
            df = pd.read_excel(file.file)
        
        imported_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Validate required fields
                required_fields = ['claim_id', 'claimant_name', 'village', 'district', 'state', 'claim_area']
                for field in required_fields:
                    if pd.isna(row.get(field)):
                        errors.append(f"Row {index + 1}: Missing required field '{field}'")
                        continue
                
                # Check if claim already exists
                existing_claim = db.query(FRAClaim).filter(
                    FRAClaim.claim_id == str(row['claim_id'])
                ).first()
                
                if existing_claim:
                    errors.append(f"Row {index + 1}: Claim ID {row['claim_id']} already exists")
                    continue
                
                # Create new claim
                fra_claim = FRAClaim(
                    claim_id=str(row['claim_id']),
                    claimant_name=str(row['claimant_name']),
                    claimant_type=str(row.get('claimant_type', 'individual')),
                    village=str(row['village']),
                    district=str(row['district']),
                    state=str(row['state']),
                    claim_area=float(row['claim_area']),
                    claim_type=str(row.get('claim_type', 'individual')),
                    status=str(row.get('status', 'pending'))
                )
                
                db.add(fra_claim)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 1}: {str(e)}")
        
        db.commit()
        
        return {
            "message": f"Import completed",
            "imported_count": imported_count,
            "total_rows": len(df),
            "errors": errors[:10]  # Limit errors to first 10
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/data/import/government-schemes")
async def import_government_schemes(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Import government schemes from CSV/Excel file"""
    try:
        if not file.filename.endswith(('.csv', '.xlsx')):
            raise HTTPException(status_code=400, detail="Only CSV and Excel files are supported")
        
        # Read file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file.file)
        else:
            df = pd.read_excel(file.file)
        
        imported_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Validate required fields
                required_fields = ['scheme_name', 'scheme_code', 'department', 'description']
                for field in required_fields:
                    if pd.isna(row.get(field)):
                        errors.append(f"Row {index + 1}: Missing required field '{field}'")
                        continue
                
                # Check if scheme already exists
                existing_scheme = db.query(GovernmentScheme).filter(
                    GovernmentScheme.scheme_code == str(row['scheme_code'])
                ).first()
                
                if existing_scheme:
                    errors.append(f"Row {index + 1}: Scheme code {row['scheme_code']} already exists")
                    continue
                
                # Parse JSON fields
                eligibility_criteria = {}
                benefits = {}
                contact_info = {}
                
                if not pd.isna(row.get('eligibility_criteria')):
                    try:
                        eligibility_criteria = json.loads(str(row['eligibility_criteria']))
                    except:
                        eligibility_criteria = {"raw": str(row['eligibility_criteria'])}
                
                if not pd.isna(row.get('benefits')):
                    try:
                        benefits = json.loads(str(row['benefits']))
                    except:
                        benefits = {"raw": str(row['benefits'])}
                
                if not pd.isna(row.get('contact_info')):
                    try:
                        contact_info = json.loads(str(row['contact_info']))
                    except:
                        contact_info = {"raw": str(row['contact_info'])}
                
                # Create new scheme
                scheme = GovernmentScheme(
                    scheme_name=str(row['scheme_name']),
                    scheme_code=str(row['scheme_code']),
                    department=str(row['department']),
                    description=str(row['description']),
                    eligibility_criteria=eligibility_criteria,
                    benefits=benefits,
                    application_process=str(row.get('application_process', '')),
                    contact_info=contact_info,
                    is_active=bool(row.get('is_active', True))
                )
                
                db.add(scheme)
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {index + 1}: {str(e)}")
        
        db.commit()
        
        return {
            "message": f"Import completed",
            "imported_count": imported_count,
            "total_rows": len(df),
            "errors": errors[:10]  # Limit errors to first 10
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users")
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    role: str = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    users = query.offset(skip).limit(limit).all()
    return users

@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user active status"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.is_active = is_active
    db.commit()
    
    return {"message": f"User status updated to {'active' if is_active else 'inactive'}"}

@router.get("/system/health")
async def get_system_health():
    """Get system health status"""
    try:
        # Check database connections
        db = next(get_db())
        db.execute("SELECT 1")
        
        mongodb = get_mongodb()
        mongodb.admin.command('ping')
        
        redis_client = get_redis()
        redis_client.ping()
        
        return {
            "status": "healthy",
            "services": {
                "postgresql": "connected",
                "mongodb": "connected",
                "redis": "connected"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

@router.get("/logs")
async def get_system_logs(
    level: str = None,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Get system logs from MongoDB"""
    mongodb = get_mongodb()
    
    query = {}
    if level:
        query["level"] = level.upper()
    
    logs = list(mongodb.log_entries.find(query).sort("timestamp", -1).limit(limit))
    
    # Convert ObjectId to string
    for log in logs:
        log["_id"] = str(log["_id"])
    
    return logs