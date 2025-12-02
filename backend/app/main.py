"""
FivMint AI - Main Application
Prediction-as-a-Service Platform
"""
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db
from app.routers import auth, predict, credits, webhooks, analytics, billing
from app.services.prediction import prediction_engine
from app.schemas import HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    print("Database initialized")
    print(f"Models loaded: {prediction_engine.get_model_status()}")
    
    yield
    
    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    description="""
    ## FivMint AI - Prediction-as-a-Service
    
    Real-time probabilistic predictions for Security, Logistics, and Finance domains.
    
    ### Features
    - **5-Minute Predictions**: Get micro-predictions within a 5-minute window
    - **Multiple Domains**: Security incident risk, logistics ETA, financial volatility
    - **Calibrated Probabilities**: Reliable probability estimates using ML ensembles
    - **Webhooks**: Get notified when predictions exceed your thresholds
    - **Credit-Based Billing**: Pay only for what you use
    
    ### Authentication
    Use either:
    - **JWT Token**: From `/auth/login` endpoint
    - **API Key**: Created at `/auth/api-keys` (prefix: `fvm_sk_`)
    """,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    start_time = datetime.utcnow()
    response = await call_next(request)
    process_time = (datetime.utcnow() - start_time).total_seconds() * 1000
    response.headers["X-Process-Time-Ms"] = str(int(process_time))
    return response


# Include routers
app.include_router(auth.router)
app.include_router(predict.router)
app.include_router(credits.router)
app.include_router(webhooks.router)
app.include_router(analytics.router)
app.include_router(billing.router)


@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "Prediction-as-a-Service Platform",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        timestamp=datetime.utcnow(),
        database="connected",
        models_loaded=prediction_engine.get_model_status()
    )


@app.get("/v1/domains", tags=["Predictions"])
async def list_domains():
    """List available prediction domains and their intents"""
    return {
        "domains": {
            "security": {
                "name": "Security",
                "description": "Security incident and risk prediction",
                "icon": "shield",
                "intents": [
                    {"id": "incident_risk", "description": "Predict incident risk in next 5 minutes"},
                    {"id": "breach_probability", "description": "Predict breach probability"},
                    {"id": "anomaly_detection", "description": "Detect behavioral anomalies"}
                ]
            },
            "logistics": {
                "name": "Logistics",
                "description": "Delivery and transport predictions",
                "icon": "truck",
                "intents": [
                    {"id": "eta_prediction", "description": "Predict estimated time of arrival"},
                    {"id": "delay_risk", "description": "Predict delay probability"},
                    {"id": "route_optimization", "description": "Suggest optimal routes"}
                ]
            },
            "finance": {
                "name": "Finance",
                "description": "Financial market predictions",
                "icon": "chart",
                "intents": [
                    {"id": "price_movement", "description": "Predict price direction"},
                    {"id": "volatility_forecast", "description": "Forecast volatility"},
                    {"id": "trend_prediction", "description": "Predict trend continuation"}
                ]
            },
            "healthcare": {
                "name": "Healthcare",
                "description": "Patient risk and medical predictions",
                "icon": "heart",
                "intents": [
                    {"id": "patient_risk", "description": "Predict patient deterioration probability"},
                    {"id": "readmission_probability", "description": "Predict 30-day readmission risk"},
                    {"id": "disease_outbreak", "description": "Predict disease spread probability"},
                    {"id": "treatment_response", "description": "Predict treatment efficacy"}
                ]
            },
            "energy": {
                "name": "Energy & Utilities",
                "description": "Grid and energy demand predictions",
                "icon": "bolt",
                "intents": [
                    {"id": "demand_forecast", "description": "Predict energy consumption"},
                    {"id": "grid_failure_risk", "description": "Predict equipment/line failure"},
                    {"id": "renewable_output", "description": "Predict solar/wind generation"},
                    {"id": "price_spike", "description": "Predict wholesale energy price spikes"}
                ]
            },
            "manufacturing": {
                "name": "Manufacturing",
                "description": "Industry 4.0 predictive maintenance",
                "icon": "factory",
                "intents": [
                    {"id": "equipment_failure", "description": "Predict machine breakdown probability"},
                    {"id": "quality_defect", "description": "Predict defect probability per batch"},
                    {"id": "supply_disruption", "description": "Predict supplier delivery issues"},
                    {"id": "yield_prediction", "description": "Predict production yield"}
                ]
            },
            "retail": {
                "name": "Retail & E-Commerce",
                "description": "Customer and inventory predictions",
                "icon": "cart",
                "intents": [
                    {"id": "demand_prediction", "description": "Predict product demand"},
                    {"id": "churn_risk", "description": "Predict customer churn probability"},
                    {"id": "conversion_probability", "description": "Predict purchase likelihood"},
                    {"id": "stockout_risk", "description": "Predict out-of-stock probability"}
                ]
            },
            "agriculture": {
                "name": "Agriculture",
                "description": "AgriTech crop and farm predictions",
                "icon": "leaf",
                "intents": [
                    {"id": "crop_yield", "description": "Predict harvest yield"},
                    {"id": "pest_outbreak", "description": "Predict pest/disease risk"},
                    {"id": "weather_impact", "description": "Predict weather effect on crops"},
                    {"id": "soil_health", "description": "Predict soil condition trends"}
                ]
            },
            "hr": {
                "name": "HR & Workforce",
                "description": "Employee and workforce predictions",
                "icon": "users",
                "intents": [
                    {"id": "employee_churn", "description": "Predict employee resignation risk"},
                    {"id": "hiring_success", "description": "Predict candidate success probability"},
                    {"id": "productivity_forecast", "description": "Predict team productivity"},
                    {"id": "burnout_risk", "description": "Predict employee burnout probability"}
                ]
            },
            "telecom": {
                "name": "Telecommunications",
                "description": "Network and subscriber predictions",
                "icon": "signal",
                "intents": [
                    {"id": "network_failure", "description": "Predict equipment/node failure"},
                    {"id": "customer_churn", "description": "Predict subscriber churn"},
                    {"id": "capacity_overload", "description": "Predict bandwidth saturation"},
                    {"id": "fraud_detection", "description": "Predict SIM/subscription fraud"}
                ]
            },
            "sports": {
                "name": "Sports & Gaming",
                "description": "Match and player predictions",
                "icon": "trophy",
                "intents": [
                    {"id": "match_outcome", "description": "Predict game/match result probability"},
                    {"id": "player_performance", "description": "Predict player stats"},
                    {"id": "injury_risk", "description": "Predict athlete injury probability"},
                    {"id": "betting_odds", "description": "Predict odds movement"}
                ]
            },
            "insurance": {
                "name": "Insurance",
                "description": "InsurTech risk and claims predictions",
                "icon": "shield-check",
                "intents": [
                    {"id": "claim_probability", "description": "Predict claim likelihood"},
                    {"id": "fraud_risk", "description": "Predict fraudulent claim probability"},
                    {"id": "loss_prediction", "description": "Predict loss severity"},
                    {"id": "policy_lapse", "description": "Predict policy cancellation"}
                ]
            },
            "automotive": {
                "name": "Automotive & Mobility",
                "description": "Vehicle and driving predictions",
                "icon": "car",
                "intents": [
                    {"id": "accident_risk", "description": "Predict collision probability"},
                    {"id": "maintenance_due", "description": "Predict component wear/failure"},
                    {"id": "traffic_prediction", "description": "Predict road congestion"},
                    {"id": "ev_range", "description": "Predict battery range"}
                ]
            }
        }
    }


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": str(exc) if settings.DEBUG else "An unexpected error occurred",
            "path": str(request.url)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
