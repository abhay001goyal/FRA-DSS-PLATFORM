from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn
from contextlib import asynccontextmanager

from app.database import init_db
from app.routers import (
    auth, 
    fra_data, 
    webgis, 
    ai_models, 
    dss, 
    satellite,
    admin
)
from app.core.config import settings

security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="FRA Atlas & WebGIS DSS API",
    description="AI-powered Forest Rights Act Atlas & WebGIS-based Decision Support System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(fra_data.router, prefix="/api/fra", tags=["FRA Data Management"])
app.include_router(webgis.router, prefix="/api/webgis", tags=["WebGIS Services"])
app.include_router(ai_models.router, prefix="/api/ai", tags=["AI Models"])
app.include_router(dss.router, prefix="/api/dss", tags=["Decision Support System"])
app.include_router(satellite.router, prefix="/api/satellite", tags=["Satellite Imagery"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])

@app.get("/")
async def root():
    return {
        "message": "FRA Atlas & WebGIS DSS API",
        "version": "1.0.0",
        "status": "active"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "FRA Atlas API"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )