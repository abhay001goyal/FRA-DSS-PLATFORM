from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
import redis
from app.core.config import settings

# PostgreSQL + PostGIS
engine = create_engine(settings.POSTGRES_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MongoDB
mongo_client = MongoClient(settings.MONGODB_URL)
mongodb = mongo_client.fra_atlas

# Redis
redis_client = redis.from_url(settings.REDIS_URL)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_mongodb():
    return mongodb

def get_redis():
    return redis_client

async def init_db():
    """Initialize database tables"""
    from app.models import postgres_models
    Base.metadata.create_all(bind=engine)