"""Lessons learned API schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class LessonLearnedCreateRequest(BaseModel):
    """Incoming payload to create a lesson learned."""

    title: str = Field(..., min_length=1, max_length=200)
    experience: str = Field(..., min_length=1, max_length=4000)
    lesson: str = Field(..., min_length=1, max_length=4000)
    category: str | None = Field(default=None, max_length=100)
    experienced_at: date | None = None


class LessonLearnedUpdateRequest(BaseModel):
    """Incoming payload to update a lesson learned."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    experience: str | None = Field(default=None, max_length=4000)
    lesson: str | None = Field(default=None, max_length=4000)
    category: str | None = Field(default=None, max_length=100)
    experienced_at: date | None = None


class LessonLearnedResponse(BaseModel):
    """Outgoing lesson learned payload."""

    id: str
    user_id: str
    title: str
    experience: str
    lesson: str
    category: str
    experienced_at: date | None = None
    created_at: datetime
    updated_at: datetime

