"""FastAPI application for corporate event management."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError

from config import settings
from db import check_database_connection, engine


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown resources."""

    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A RESTful API for managing corporate events, "
        "employee registrations and event capacity."
    ),
    version=settings.APP_VERSION,
    contact={
        "name": "Yasir Aman",
    },
    lifespan=lifespan,
)


@app.get("/", tags=["General"])
async def root() -> dict[str, str]:
    """Return basic application information."""

    return {
        "message": "Welcome to Corporate Event Management API",
        "company": "Acme Corp",
        "version": app.version,
        "documentation": "/docs",
    }


@app.get("/health", tags=["General"])
async def health_check() -> dict[str, str]:
    """Check whether the API is running."""

    return {
        "status": "healthy",
        "service": settings.APP_NAME,
    }


@app.get(
    "/health/database",
    tags=["General"],
    responses={
        503: {"description": "Database unavailable"},
    },
)
async def database_health_check() -> dict[str, str]:
    """Check PostgreSQL database connectivity."""

    try:
        connected = await check_database_connection()
    except (SQLAlchemyError, OSError, TimeoutError):
        logger.exception("Database connectivity check failed")
        connected = False

    if not connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed",
        )

    return {
        "status": "healthy",
        "database": "PostgreSQL",
        "connection": "successful",
    }