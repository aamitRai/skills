"""Life rule Beanie document models."""

from datetime import datetime, timezone

from beanie import Document
from pydantic import Field


class LifeRule(Document):
    """User-scoped life rule document."""

    user_id: str = Field(index=True)
    title: str
    description: str
    category: str = ""
    sort_order: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "life_rules"
        indexes = [
            [
                ("user_id", 1),
                ("sort_order", 1),
            ],
            [
                ("user_id", 1),
                ("category", 1),
            ],
        ]


LifeRuleInDB = LifeRule

