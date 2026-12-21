"""FastAPI application for corporate event management."""



import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Path, status
from sqlalchemy.exc import SQLAlchemyError

from config import settings
from db import check_database_connection, engine, get_db

from sqlalchemy.ext.asyncio import AsyncSession

import services
from schemas import EventResponse, UserCreate, UserResponse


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

# ----------------------------------------
# Event management endpoints
# ----------------------------------------


@app.get(
    "/events",
    response_model=list[EventResponse],
    status_code=status.HTTP_200_OK,
    tags=["Events"],
    summary="Retrieve all events",
)
async def list_events(
    db: AsyncSession = Depends(get_db),
):
    """Retrieve all corporate events ordered by event date."""

    return await services.get_events(db)

@app.get(
    "/events/{id}",
    response_model=EventResponse,
    status_code=status.HTTP_200_OK,
    tags=["Events"],
    summary="Retrieve a specific event",
    responses={
        404: {"description": "Event not found"},
    },
)
async def read_event(
    id: int = Path(
        ...,
        gt=0,
        le=2147483647,
        description="Unique event ID",
    ),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve a corporate event using its unique ID."""

    event = await services.get_event_by_id(db, id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


# ----------------------------------------
# Authentication endpoints
# ----------------------------------------


@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"],
    summary="Create an employee account",
    responses={
        409: {"description": "Email already registered"},
    },
)
async def register_employee(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create an employee account using a unique email address."""

    try:
        return await services.create_user(db, user_data)

    except services.EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        ) from exc