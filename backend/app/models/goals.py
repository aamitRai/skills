"""Goal card Beanie document model."""

from datetime import datetime, timezone

from beanie import Document
from pydantic import Field


class GoalCard(Document):
    """User-scoped goal card document."""

    user_id: str = Field(index=True)
    title: str
    goal_items: list[str] = Field(default_factory=list)
    sort_order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "goal_cards"
        indexes = [
            [
                ("user_id", 1),
                ("sort_order", 1),
            ],
            [
                ("user_id", 1),
                ("title", 1),
            ],
        ]


GoalCardInDB = GoalCard
