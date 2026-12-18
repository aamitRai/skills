"""Seed life rules from JSON data into MongoDB."""

import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import certifi
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings
from app.models.life_rules import LifeRule
from app.models.settings import UserSettings
from app.repositories.life_rules_repository import LifeRuleRepository
from app.repositories.settings_repository import SettingsRepository
from app.services.life_rules_service import LifeRuleService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_life_rules() -> None:
    """Seed life rules for a specific user ID."""
    user_id = os.getenv("LIFE_RULES_SEED_USER_ID")
    if not user_id:
        logger.error("LIFE_RULES_SEED_USER_ID is required")
        raise SystemExit(1)

    client = AsyncIOMotorClient(
        settings.MONGODB_URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[LifeRule, UserSettings],
    )

    service = LifeRuleService(LifeRuleRepository(), SettingsRepository())
    inserted = await service.bootstrap_defaults(user_id)

    logger.info("Seeded %d life rules for user %s", inserted, user_id)
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_life_rules())
