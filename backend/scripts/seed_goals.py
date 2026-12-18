"""Seed goal cards from JSON data into MongoDB."""

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import certifi
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings
from app.models.goals import GoalCard
from app.models.settings import UserSettings
from app.repositories.goals_repository import GoalCardRepository
from app.repositories.settings_repository import SettingsRepository
from app.services.goals_service import GoalCardService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_goals() -> None:
    """Seed goal cards for a specific user ID."""
    user_id = os.getenv("GOALS_SEED_USER_ID")
    if not user_id:
        logger.error("GOALS_SEED_USER_ID is required")
        raise SystemExit(1)

    client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[GoalCard, UserSettings],
    )

    service = GoalCardService(GoalCardRepository(), SettingsRepository())
    inserted = await service.bootstrap_defaults(user_id)

    if inserted == 0:
        logger.info("No goal cards inserted for user %s", user_id)
    else:
        logger.info("Seeded %d goal cards for user %s", inserted, user_id)

    client.close()


if __name__ == "__main__":
    asyncio.run(seed_goals())
