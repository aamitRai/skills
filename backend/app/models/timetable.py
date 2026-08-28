"""Timetable Beanie document models."""

from datetime import datetime, timezone

from beanie import Document
from pydantic import Field


class TimetableTemplate(Document):
    """Reusable weekly timetable template."""

    user_id: str = Field(index=True)
    name: str
    template_type: str = Field(default="custom")
    is_default: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "timetable_templates"
        indexes = [
            [
                ("user_id", 1),
                ("name", 1),
            ],
            [
                ("user_id", 1),
                ("template_type", 1),
            ],
        ]


class TimetableTask(Document):
    """Task belonging to a timetable template or custom schedule."""

    user_id: str = Field(index=True)
    template_id: str | None = Field(default=None, index=True)
    custom_schedule_id: str | None = Field(default=None, index=True)
    title: str
    emoji: str = ""
    category_id: str | None = Field(default=None, index=True)
    description: str = ""
    start_time: str
    end_time: str
    duration_minutes: int | None = None
    priority: str = "medium"
    color: str = "#4FD1C5"
    sort_order: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "timetable_tasks"
        indexes = [
            [
                ("user_id", 1),
                ("template_id", 1),
            ],
            [
                ("user_id", 1),
                ("custom_schedule_id", 1),
            ],
            [
                ("user_id", 1),
                ("sort_order", 1),
            ],
        ]


class TimetableScheduleDay(Document):
    """Maps a weekday to its active template or custom schedule."""

    user_id: str = Field(index=True)
    day_of_week: str = Field(index=True)
    template_id: str = Field(index=True)
    default_template_id: str = Field(index=True)
    is_custom: bool = False
    custom_schedule_id: str | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "schedule_days"
        indexes = [
            [
                ("user_id", 1),
                ("day_of_week", 1),
            ],
        ]


class CustomSchedule(Document):
    """Detached custom schedule for a single weekday."""

    user_id: str = Field(index=True)
    day_of_week: str = Field(index=True)
    name: str
    source_template_id: str | None = Field(default=None, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "custom_schedules"
        indexes = [
            [
                ("user_id", 1),
                ("day_of_week", 1),
            ],
        ]


TimetableTemplateInDB = TimetableTemplate
TimetableTaskInDB = TimetableTask
TimetableScheduleDayInDB = TimetableScheduleDay
CustomScheduleInDB = CustomSchedule
