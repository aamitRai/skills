"""Timetable API schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


DayOfWeek = Literal[
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

TemplateType = Literal["weekday", "weekend", "custom"]


class TimetableTemplateCreateRequest(BaseModel):
    """Incoming payload to create a timetable template."""

    name: str = Field(..., min_length=1, max_length=200)
    template_type: TemplateType = "custom"
    is_default: bool = False


class TimetableTemplateUpdateRequest(BaseModel):
    """Incoming payload to update a timetable template."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    template_type: TemplateType | None = None
    is_default: bool | None = None


class TimetableTaskCreateRequest(BaseModel):
    """Incoming payload to create a timetable task."""

    template_id: str | None = None
    custom_schedule_id: str | None = None
    title: str = Field(..., min_length=1, max_length=200)
    emoji: str = Field(default="", max_length=16)
    category_id: str | None = None
    description: str = Field(default="", max_length=2000)
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$")
    duration_minutes: int | None = Field(default=None, ge=0)
    priority: str = Field(default="medium", max_length=20)
    color: str = Field(default="#4FD1C5", max_length=32)
    sort_order: int | None = Field(default=None, ge=0)
    is_active: bool = True


class TimetableTaskUpdateRequest(BaseModel):
    """Incoming payload to update a timetable task."""

    template_id: str | None = None
    custom_schedule_id: str | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    emoji: str | None = Field(default=None, max_length=16)
    category_id: str | None = None
    description: str | None = Field(default=None, max_length=2000)
    start_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    end_time: str | None = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    duration_minutes: int | None = Field(default=None, ge=0)
    priority: str | None = Field(default=None, max_length=20)
    color: str | None = Field(default=None, max_length=32)
    sort_order: int | None = Field(default=None, ge=0)
    is_active: bool | None = None


class TimetableTaskResponse(BaseModel):
    """Outgoing task payload."""

    id: str
    user_id: str
    template_id: str | None = None
    custom_schedule_id: str | None = None
    title: str
    emoji: str
    category_id: str | None = None
    description: str
    start_time: str
    end_time: str
    duration_minutes: int | None = None
    priority: str
    color: str
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TimetableTemplateSummary(BaseModel):
    """Compact timetable template payload."""

    id: str
    name: str
    template_type: TemplateType
    is_default: bool


class CustomScheduleSummary(BaseModel):
    """Compact custom schedule payload."""

    id: str
    day_of_week: DayOfWeek
    name: str
    source_template_id: str | None = None


class TimetableTemplateResponse(BaseModel):
    """Outgoing template payload with nested tasks."""

    id: str
    user_id: str
    name: str
    template_type: TemplateType
    is_default: bool
    tasks: list[TimetableTaskResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ScheduleDayResponse(BaseModel):
    """Outgoing schedule day payload."""

    id: str
    user_id: str
    day_of_week: DayOfWeek
    template_id: str
    default_template_id: str
    is_custom: bool
    custom_schedule_id: str | None = None
    template: TimetableTemplateSummary
    custom_schedule: CustomScheduleSummary | None = None
    tasks: list[TimetableTaskResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class TodayScheduleResponse(ScheduleDayResponse):
    """Outgoing current-day schedule payload."""

    current_time: str
    current_task: TimetableTaskResponse | None = None
    next_task: TimetableTaskResponse | None = None


class WeekScheduleResponse(BaseModel):
    """Outgoing weekly schedule payload."""

    days: list[ScheduleDayResponse] = Field(default_factory=list)
