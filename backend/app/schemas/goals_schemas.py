"""Goal card API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class GoalCardCreateRequest(BaseModel):
    """Incoming payload to create a goal card."""

    title: str = Field(..., min_length=1, max_length=200)
    goal_items: list[str] = Field(default_factory=list)
    sort_order: int | None = Field(default=None, ge=0)


class GoalCardUpdateRequest(BaseModel):
    """Incoming payload to update a goal card."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    goal_items: list[str] | None = None
    sort_order: int | None = Field(default=None, ge=0)


class GoalCardResponse(BaseModel):
    """Outgoing goal card payload."""

    id: str
    user_id: str
    title: str
    goal_items: list[str] = Field(default_factory=list)
    sort_order: int
    created_at: datetime
    updated_at: datetime
