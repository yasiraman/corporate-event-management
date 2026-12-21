"""Business logic and database operations for corporate events."""
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth import hash_password
from models import Event, User
from schemas import UserCreate

async def get_events(db: AsyncSession) -> list[Event]:
    """Retrieve all events ordered by event date and ID."""

    statement = select(Event).order_by(
        Event.event_date.asc(),
        Event.id.asc(),
    )

    result = await db.execute(statement)

    return list(result.scalars().all())


async def get_event_by_id(
    db: AsyncSession,
    event_id: int,
) -> Event | None:
    """Retrieve an event by its primary key."""

    return await db.get(Event, event_id)

# ----------------------------------------
# Employee account services
# ----------------------------------------


class EmailAlreadyExistsError(Exception):
    """Raised when an employee email is already registered."""


async def get_user_by_email(
    db: AsyncSession,
    email: str,
) -> User | None:
    """Retrieve an employee using their normalized email."""

    statement = select(User).where(
        User.email == email.strip().lower()
    )

    result = await db.execute(statement)

    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    user_data: UserCreate,
) -> User:
    """Create an employee account with a hashed password."""

    existing_user = await get_user_by_email(
        db,
        user_data.email,
    )

    if existing_user is not None:
        raise EmailAlreadyExistsError()

    # Run CPU-intensive hashing outside the async event loop.
    hashed_password = await run_in_threadpool(
        hash_password,
        user_data.password.get_secret_value(),
    )

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_password,
    )

    db.add(new_user)

    try:
        await db.commit()

    except IntegrityError as exc:
        await db.rollback()

        # Handle simultaneous registrations for the same email.
        if await get_user_by_email(db, user_data.email):
            raise EmailAlreadyExistsError() from exc

        raise

    await db.refresh(new_user)

    return new_user