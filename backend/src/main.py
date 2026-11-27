"""Main FastAPI application for MediAgent."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config.logging import setup_logging_from_settings, get_logger
from src.config.settings import settings
from src.entrypoints.api.api import api_router

# Initialize centralized logging first
setup_logging_from_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info(f"Starting MediAgent v0.1.0")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {settings.DEBUG}")

    yield

    # Shutdown
    logger.info("Shutting down application...")

app = FastAPI(
    title="MediAgent",
    description="MediAgent - AI-Powered Medical Triage & Clinical Decision Support Platform",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware configured from settings / environment
origins = settings.BACKEND_CORS_ORIGINS if isinstance(settings.BACKEND_CORS_ORIGINS, list) else [o.strip() for o in str(settings.BACKEND_CORS_ORIGINS).split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all API routers
app.include_router(api_router)
