from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import numpy as np
import cv2
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from datetime import datetime
from app.database import get_db, get_mongodb
from app.models.postgres_models import AIModel, FRAClaim, SatelliteAnalysis
from app.models.mongodb_models import AIAnalysisResult
from app.core.security import get_current_user
from app.core.config import settings

router = APIRouter()

class LandCoverClassifier:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.is_trained = False
        
    def extract_features(self, image_path: str) -> np.ndarray:
        """Extract features from satellite image"""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Convert to different color spaces
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Extract statistical features
        features = []
        
        # RGB channels
        for channel in cv2.split(image):
            features.extend([
                np.mean(channel),
                np.std(channel),
                np.median(channel)
            ])
        
        # HSV channels
        for channel in cv2.split(hsv):
            features.extend([
                np.mean(channel),
                np.std(channel)
            ])
        
        # Texture features (using gray image)
        features.extend([
            np.mean(gray),
            np.std(gray),
            np.var(gray)
        ])
        
        return np.array(features)
    
    def train(self, X: np.ndarray, y: np.ndarray):
        """Train the model"""
        self.model.fit(X, y)
        self.is_trained = True
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get prediction probabilities"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        return self.model.predict_proba(X)

# Global model instance
land_cover_classifier = LandCoverClassifier()

@router.post("/models/train/land-cover")
async def train_land_cover_model(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Train land cover classification model"""
    try:
        # Get training data from satellite analysis
        analyses = db.query(SatelliteAnalysis).filter(
            SatelliteAnalysis.analysis_type == "land_cover"
        ).all()
        
        if len(analyses) < 10:
            raise HTTPException(
                status_code=400,
                detail="Insufficient training data. Need at least 10 samples."
            )
        
        X = []
        y = []
        
        for analysis in analyses:
            if analysis.processed_image_path and os.path.exists(analysis.processed_image_path):
                try:
                    features = land_cover_classifier.extract_features(analysis.processed_image_path)
                    X.append(features)
                    
                    # Extract land cover type from analysis results
                    results = analysis.analysis_results or {}
                    land_cover_type = results.get('land_cover_type', 'unknown')
                    y.append(land_cover_type)
                except Exception as e:
                    continue
        
        if len(X) < 5:
            raise HTTPException(
                status_code=400,
                detail="Insufficient valid training samples"
            )
        
        X = np.array(X)
        y = np.array(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train model
        land_cover_classifier.train(X_train, y_train)
        
        # Evaluate model
        y_pred = land_cover_classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Save model
        model_path = os.path.join(settings.MODEL_PATH, "land_cover_model.pkl")
        os.makedirs(settings.MODEL_PATH, exist_ok=True)
        joblib.dump(land_cover_classifier.model, model_path)
        
        # Save model metadata to database
        model_record = AIModel(
            model_name="land_cover_classifier",
            model_type="classification",
            version="1.0",
            model_path=model_path,
            accuracy_score=accuracy,
            training_data_size=len(X_train),
            last_trained=datetime.utcnow(),
            parameters={"n_estimators": 100, "random_state": 42}
        )
        db.add(model_record)
        db.commit()
        
        return {
            "message": "Model trained successfully",
            "accuracy": accuracy,
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/models/predict/land-cover")
async def predict_land_cover(
    image: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Predict land cover from satellite image"""
    try:
        if not land_cover_classifier.is_trained:
            raise HTTPException(
                status_code=400,
                detail="Model not trained. Please train the model first."
            )
        
        # Save uploaded image
        upload_dir = settings.UPLOAD_DIR
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, f"temp_{datetime.now().timestamp()}_{image.filename}")
        with open(file_path, "wb") as buffer:
            content = await image.read()
            buffer.write(content)
        
        try:
            # Extract features and predict
            features = land_cover_classifier.extract_features(file_path)
            features = features.reshape(1, -1)
            
            prediction = land_cover_classifier.predict(features)[0]
            probabilities = land_cover_classifier.predict_proba(features)[0]
            
            # Get class names
            class_names = land_cover_classifier.model.classes_
            prob_dict = {class_names[i]: float(prob) for i, prob in enumerate(probabilities)}
            
            # Save analysis result to MongoDB
            mongodb = get_mongodb()
            analysis_result = AIAnalysisResult(
                analysis_id=f"land_cover_{datetime.now().timestamp()}",
                model_name="land_cover_classifier",
                input_data={"image_path": file_path},
                predictions={"land_cover_type": prediction},
                confidence_scores=prob_dict,
                processing_time=0.1  # Placeholder
            )
            
            mongodb.ai_analysis_results.insert_one(analysis_result.dict())
            
            return {
                "prediction": prediction,
                "confidence_scores": prob_dict,
                "analysis_id": analysis_result.analysis_id
            }
            
        finally:
            # Clean up temporary file
            if os.path.exists(file_path):
                os.remove(file_path)
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/models")
async def get_ai_models(db: Session = Depends(get_db)):
    """Get list of available AI models"""
    models = db.query(AIModel).filter(AIModel.is_active == True).all()
    return models

@router.get("/models/{model_id}")
async def get_model_details(model_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific model"""
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model

@router.post("/models/{model_id}/retrain")
async def retrain_model(
    model_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrain a specific model with new data"""
    model = db.query(AIModel).filter(AIModel.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    if model.model_name == "land_cover_classifier":
        return await train_land_cover_model(current_user, db)
    else:
        raise HTTPException(status_code=400, detail="Model type not supported for retraining")

@router.get("/analysis/results")
async def get_analysis_results(
    skip: int = 0,
    limit: int = 100,
    model_name: str = None
):
    """Get AI analysis results from MongoDB"""
    mongodb = get_mongodb()
    query = {}
    if model_name:
        query["model_name"] = model_name
    
    results = list(mongodb.ai_analysis_results.find(query).skip(skip).limit(limit))
    
    # Convert ObjectId to string for JSON serialization
    for result in results:
        result["_id"] = str(result["_id"])
    
    return results