"""Life rule API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class LifeRuleCreateRequest(BaseModel):
    """Incoming payload to create a life rule."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=2000)
    category: str | None = Field(default=None, max_length=100)
    sort_order: int | None = Field(default=None, ge=0)


class LifeRuleUpdateRequest(BaseModel):
    """Incoming payload to update a life rule."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    category: str | None = Field(default=None, max_length=100)
    sort_order: int | None = Field(default=None, ge=0)


class LifeRuleResponse(BaseModel):
    """Outgoing life rule payload."""

    id: str
    user_id: str
    title: str
    description: str
    category: str
    sort_order: int
    created_at: datetime
    updated_at: datetime

