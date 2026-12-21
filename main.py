"""
Corporate Event Management API.

Application entry point for Acme Corp's
internal event management system.
"""

from fastapi import FastAPI


app = FastAPI(
    title="Corporate Event Management API",
    description=(
        "A RESTful API for managing corporate events, "
        "employee registrations and event capacity."
    ),
    version="0.1.0",
    contact={
        "name": "Yasir Aman",
    },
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
        "service": "Corporate Event Management API",
    }