"""Business logic and database operations for corporate events."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event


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