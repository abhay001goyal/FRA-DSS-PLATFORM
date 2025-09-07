# FRA Atlas & WebGIS DSS Backend

AI-powered Forest Rights Act Atlas & WebGIS-based Decision Support System Backend API.

## Features

- **FRA Data Management**: Complete CRUD operations for Forest Rights Act claims
- **WebGIS Integration**: Geospatial data handling with PostGIS
- **AI/ML Models**: Land cover classification, change detection, and encroachment analysis
- **Satellite Imagery**: Integration with satellite data sources
- **Decision Support System**: Government scheme recommendations
- **Admin Panel**: Data import/export and system management

## Technology Stack

- **Framework**: FastAPI
- **Databases**: PostgreSQL + PostGIS, MongoDB
- **AI/ML**: Scikit-learn, TensorFlow, OpenCV
- **Geospatial**: GeoAlchemy2, Shapely, GeoPandas
- **Cache**: Redis
- **Authentication**: JWT tokens

## Quick Start

### Using Docker (Recommended)

1. Clone the repository
2. Copy `.env.example` to `.env` and configure your settings
3. Run with Docker Compose:

```bash
docker-compose up -d
```

The API will be available at `http://localhost:8000`

### Manual Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up databases:
   - PostgreSQL with PostGIS extension
   - MongoDB
   - Redis

3. Configure environment variables in `.env`

4. Run the application:
```bash
uvicorn main:app --reload
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### FRA Data Management
- `POST /api/fra/claims` - Create FRA claim
- `GET /api/fra/claims` - List FRA claims
- `GET /api/fra/claims/{claim_id}` - Get specific claim
- `PUT /api/fra/claims/{claim_id}` - Update claim
- `DELETE /api/fra/claims/{claim_id}` - Delete claim

### WebGIS Services
- `GET /api/webgis/bounds` - Get map bounds
- `GET /api/webgis/claims/geojson` - Get claims as GeoJSON
- `GET /api/webgis/spatial/intersect` - Spatial intersection queries
- `GET /api/webgis/spatial/buffer` - Buffer queries

### AI Models
- `POST /api/ai/models/train/land-cover` - Train land cover model
- `POST /api/ai/models/predict/land-cover` - Predict land cover
- `GET /api/ai/models` - List AI models

### Satellite Imagery
- `POST /api/satellite/images/fetch` - Fetch satellite images
- `GET /api/satellite/images` - List satellite images
- `POST /api/satellite/analysis/land-cover` - Analyze land cover
- `POST /api/satellite/analysis/change-detection` - Change detection
- `POST /api/satellite/analysis/encroachment` - Encroachment analysis

### Decision Support System
- `POST /api/dss/recommendations/generate` - Generate recommendations
- `GET /api/dss/recommendations/{fra_claim_id}` - Get recommendations
- `GET /api/dss/schemes` - List government schemes
- `POST /api/dss/schemes` - Create government scheme

### Admin
- `GET /api/admin/dashboard/stats` - Dashboard statistics
- `POST /api/admin/data/import/fra-claims` - Import FRA claims
- `POST /api/admin/data/import/government-schemes` - Import schemes
- `GET /api/admin/system/health` - System health check

## Database Schema

### PostgreSQL (Main Data)
- `users` - User accounts and authentication
- `fra_claims` - Forest Rights Act claims with geospatial data
- `satellite_analysis` - Satellite imagery analysis results
- `government_schemes` - Government welfare schemes
- `dss_recommendations` - Decision support recommendations
- `ai_models` - AI model metadata

### MongoDB (Document Storage)
- `satellite_images` - Satellite imagery metadata
- `ai_analysis_results` - AI analysis results
- `community_profiles` - Community demographic data
- `log_entries` - System logs

## Development

### Project Structure
```
backend/
├── app/
│   ├── core/           # Configuration and security
│   ├── models/         # Database models
│   ├── routers/        # API route handlers
│   ├── schemas/        # Pydantic schemas
│   └── database.py     # Database configuration
├── main.py            # FastAPI application
├── requirements.txt   # Python dependencies
├── docker-compose.yml # Docker services
└── Dockerfile        # Container configuration
```

### Adding New Features

1. Create models in `app/models/`
2. Define schemas in `app/schemas/`
3. Implement routes in `app/routers/`
4. Add to main application in `main.py`

## Deployment

### Production Considerations

1. **Security**:
   - Change default SECRET_KEY
   - Use HTTPS
   - Configure proper CORS origins
   - Set up proper authentication

2. **Database**:
   - Use managed database services
   - Set up proper backups
   - Configure connection pooling

3. **Monitoring**:
   - Set up logging
   - Monitor system health
   - Track API usage

4. **Scaling**:
   - Use load balancers
   - Implement caching strategies
   - Consider microservices architecture

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.