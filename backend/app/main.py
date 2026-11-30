import logging
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

from contextlib import asynccontextmanager
from app.api import analyze, reports, auth, dashboard, sandbox
from app.services.detection_engine import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading ML Model...")
    engine.load_model()
    yield

app = FastAPI(
    title="PhishShield AI Backend",
    description="Core detection engine and APIs",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(analyze.router, prefix="/api/v1", tags=["Analysis"])
app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["Investigator Dashboard"])
app.include_router(sandbox.router, prefix="/api/v1", tags=["Sandbox"])
# Restrictive CORS setup
origins = [
    "http://localhost:5173", # Local dev portal
    # Extension IDs will be added here
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Rate limiting stub
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # TODO: Implement proper rate limiting (e.g., Redis based token bucket)
    # Placeholder implementation
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

@app.get("/health")
async def health_check():
    logger.info("Health check endpoint called")
    return {"status": "ok", "service": "PhishShield AI Backend"}
