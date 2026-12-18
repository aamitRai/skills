"""Seed lessons learned from JSON data into MongoDB."""

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import certifi
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings
from app.models.lessons_learned import LessonLearned
from app.models.settings import UserSettings
from app.repositories.lessons_learned_repository import LessonLearnedRepository
from app.repositories.settings_repository import SettingsRepository
from app.services.lessons_learned_service import LessonLearnedService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_lessons_learned() -> None:
    """Seed lessons learned for a specific user ID."""
    user_id = os.getenv("LESSONS_LEARNED_SEED_USER_ID")
    if not user_id:
        logger.error("LESSONS_LEARNED_SEED_USER_ID is required")
        raise SystemExit(1)

    client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[LessonLearned, UserSettings],
    )

    service = LessonLearnedService(LessonLearnedRepository(), SettingsRepository())
    inserted = await service.bootstrap_defaults(user_id)

    logger.info("Seeded %d lessons learned for user %s", inserted, user_id)
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_lessons_learned())
