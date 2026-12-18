"""Lessons learned Beanie document models."""

from datetime import date, datetime, timezone

from beanie import Document
from pydantic import Field


class LessonLearned(Document):
    """User-scoped lesson learned document."""

    user_id: str = Field(index=True)
    title: str
    experience: str
    lesson: str
    category: str = ""
    experienced_at: date | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "lessons_learned"
        indexes = [
            [
                ("user_id", 1),
                ("experienced_at", -1),
            ],
            [
                ("user_id", 1),
                ("category", 1),
            ],
        ]


LessonLearnedInDB = LessonLearned

