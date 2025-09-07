from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any
from app.database import get_db, get_mongodb
from app.models.postgres_models import FRAClaim
from app.core.security import get_current_user
import json

router = APIRouter()

@router.get("/bounds")
async def get_map_bounds(
    state: str = Query(None),
    district: str = Query(None),
    db: Session = Depends(get_db)
):
    """Get bounding box for map view based on FRA claims"""
    query = db.query(FRAClaim)
    
    if state:
        query = query.filter(FRAClaim.state.ilike(f"%{state}%"))
    if district:
        query = query.filter(FRAClaim.district.ilike(f"%{district}%"))
    
    # Get bounds using PostGIS
    bounds_query = text("""
        SELECT 
            ST_XMin(ST_Collect(geometry)) as min_lon,
            ST_YMin(ST_Collect(geometry)) as min_lat,
            ST_XMax(ST_Collect(geometry)) as max_lon,
            ST_YMax(ST_Collect(geometry)) as max_lat
        FROM fra_claims 
        WHERE geometry IS NOT NULL
    """)
    
    result = db.execute(bounds_query).fetchone()
    
    if result and result[0] is not None:
        return {
            "bounds": {
                "min_lon": float(result[0]),
                "min_lat": float(result[1]),
                "max_lon": float(result[2]),
                "max_lat": float(result[3])
            }
        }
    else:
        # Default bounds for India
        return {
            "bounds": {
                "min_lon": 68.0,
                "min_lat": 6.0,
                "max_lon": 97.0,
                "max_lat": 37.0
            }
        }

@router.get("/claims/geojson")
async def get_claims_geojson(
    state: str = Query(None),
    district: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    """Get FRA claims as GeoJSON for map visualization"""
    query = db.query(FRAClaim)
    
    if state:
        query = query.filter(FRAClaim.state.ilike(f"%{state}%"))
    if district:
        query = query.filter(FRAClaim.district.ilike(f"%{district}%"))
    if status:
        query = query.filter(FRAClaim.status == status)
    
    claims = query.all()
    
    features = []
    for claim in claims:
        if claim.geometry:
            # Convert PostGIS geometry to GeoJSON
            geom_query = text("""
                SELECT ST_AsGeoJSON(geometry) as geojson
                FROM fra_claims 
                WHERE id = :claim_id
            """)
            result = db.execute(geom_query, {"claim_id": claim.id}).fetchone()
            
            if result:
                geometry = json.loads(result[0])
                feature = {
                    "type": "Feature",
                    "geometry": geometry,
                    "properties": {
                        "id": claim.id,
                        "claim_id": claim.claim_id,
                        "claimant_name": claim.claimant_name,
                        "claimant_type": claim.claimant_type,
                        "village": claim.village,
                        "district": claim.district,
                        "state": claim.state,
                        "claim_area": claim.claim_area,
                        "claim_type": claim.claim_type,
                        "status": claim.status,
                        "submission_date": claim.submission_date.isoformat() if claim.submission_date else None,
                        "decision_date": claim.decision_date.isoformat() if claim.decision_date else None
                    }
                }
                features.append(feature)
    
    return {
        "type": "FeatureCollection",
        "features": features
    }

@router.get("/spatial/intersect")
async def spatial_intersect(
    geometry: str = Query(..., description="GeoJSON geometry as string"),
    db: Session = Depends(get_db)
):
    """Find FRA claims that intersect with given geometry"""
    try:
        geom_data = json.loads(geometry)
        geom_wkt = json.dumps(geom_data)
        
        query = text("""
            SELECT id, claim_id, claimant_name, village, district, state, 
                   claim_area, claim_type, status,
                   ST_AsGeoJSON(geometry) as geometry
            FROM fra_claims 
            WHERE ST_Intersects(geometry, ST_GeomFromGeoJSON(:geom))
        """)
        
        result = db.execute(query, {"geom": geom_wkt}).fetchall()
        
        features = []
        for row in result:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row.geometry),
                "properties": {
                    "id": row.id,
                    "claim_id": row.claim_id,
                    "claimant_name": row.claimant_name,
                    "village": row.village,
                    "district": row.district,
                    "state": row.state,
                    "claim_area": float(row.claim_area),
                    "claim_type": row.claim_type,
                    "status": row.status
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid GeoJSON geometry")

@router.get("/spatial/buffer")
async def spatial_buffer(
    longitude: float = Query(...),
    latitude: float = Query(...),
    radius: float = Query(..., description="Radius in meters"),
    db: Session = Depends(get_db)
):
    """Find FRA claims within buffer radius of a point"""
    query = text("""
        SELECT id, claim_id, claimant_name, village, district, state, 
               claim_area, claim_type, status,
               ST_AsGeoJSON(geometry) as geometry,
               ST_Distance(geometry, ST_GeomFromText('POINT(:lon :lat)', 4326)) as distance
        FROM fra_claims 
        WHERE ST_DWithin(geometry, ST_GeomFromText('POINT(:lon :lat)', 4326), :radius)
        ORDER BY distance
    """)
    
    result = db.execute(query, {
        "lon": longitude,
        "lat": latitude,
        "radius": radius
    }).fetchall()
    
    features = []
    for row in result:
        feature = {
            "type": "Feature",
            "geometry": json.loads(row.geometry),
            "properties": {
                "id": row.id,
                "claim_id": row.claim_id,
                "claimant_name": row.claimant_name,
                "village": row.village,
                "district": row.district,
                "state": row.state,
                "claim_area": float(row.claim_area),
                "claim_type": row.claim_type,
                "status": row.status,
                "distance": float(row.distance)
            }
        }
        features.append(feature)
    
    return {
        "type": "FeatureCollection",
        "features": features
    }

@router.get("/layers")
async def get_available_layers():
    """Get list of available map layers"""
    return {
        "layers": [
            {
                "id": "fra_claims",
                "name": "FRA Claims",
                "type": "vector",
                "description": "Forest Rights Act claims"
            },
            {
                "id": "satellite_imagery",
                "name": "Satellite Imagery",
                "type": "raster",
                "description": "Recent satellite imagery"
            },
            {
                "id": "land_cover",
                "name": "Land Cover",
                "type": "vector",
                "description": "Land cover classification"
            },
            {
                "id": "administrative",
                "name": "Administrative Boundaries",
                "type": "vector",
                "description": "State, district, and village boundaries"
            }
        ]
    }