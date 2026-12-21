"""Pydantic schemas for request validation and API responses."""

from datetime import datetime
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    StringConstraints,
    field_validator,
)
# Reusable validation types.

FullName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=150,
    ),
]

EventTitle = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=200,
    ),
]

EventLocation = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=255,
    ),
]

EventDescription = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
    ),
]

PositiveID = Annotated[int, Field(gt=0, strict=True)]

PositiveCapacity = Annotated[
    int,
    Field(gt=0, strict=True, le=2147483647),
]

# ----------------------------------------
# User schemas
# ----------------------------------------


class UserBase(BaseModel):
    """Shared employee account information."""

    full_name: FullName

    email: EmailStr = Field(max_length=255)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Normalize employee email addresses."""

        return value.lower()


class UserCreate(UserBase):
    """Validate new employee account information."""

    model_config = ConfigDict(extra="forbid")

    password: SecretStr = Field(
        min_length=8,
        max_length=128,
    )


class UserResponse(UserBase):
    """Return employee information without password fields."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

# ----------------------------------------
# Event schemas
# ----------------------------------------


class EventBase(BaseModel):
    """Shared event information and validation rules."""

    title: EventTitle

    description: EventDescription

    event_date: AwareDatetime

    location: EventLocation

    max_capacity: PositiveCapacity


class EventCreate(EventBase):
    """Validate event creation requests."""

    model_config = ConfigDict(extra="forbid")


class EventUpdate(EventBase):
    """Validate complete event updates through PUT."""

    model_config = ConfigDict(extra="forbid")


class EventResponse(EventBase):
    """Return event information from the database."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

# ----------------------------------------
# Registration schemas
# ----------------------------------------


class RegistrationCreate(BaseModel):
    """Validate an employee registration request."""

    model_config = ConfigDict(extra="forbid")

    user_id: PositiveID


class RegistrationResponse(BaseModel):
    """Return event registration information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    user_id: int
    registered_at: datetime