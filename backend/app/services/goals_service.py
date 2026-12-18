"""Goal card service."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.constants import error_messages as err
from app.constants import log_messages as log
from app.exceptions.app_exceptions import (
    GoalCardNotFoundError,
    GoalCardValidationError,
)
from app.models.goals import GoalCardInDB
from app.repositories.goals_repository import GoalCardRepository
from app.repositories.settings_repository import SettingsRepository
from app.schemas.goals_schemas import (
    GoalCardCreateRequest,
    GoalCardResponse,
    GoalCardUpdateRequest,
)

logger = logging.getLogger(__name__)

_SEED_DATA_FILE = Path(__file__).parents[1] / "data" / "goals.json"


def _normalize_goal_items(items: list[str] | None) -> list[str]:
    """Strip empty goal items while preserving order."""
    if items is None:
        return []
    return [item.strip() for item in items if item and item.strip()]


def _goal_to_response(goal: GoalCardInDB) -> GoalCardResponse:
    """Convert a GoalCard document to a response model."""
    return GoalCardResponse(
        id=str(goal.id),
        user_id=goal.user_id,
        title=goal.title,
        goal_items=goal.goal_items,
        sort_order=goal.sort_order,
        created_at=goal.created_at,
        updated_at=goal.updated_at,
    )


class GoalCardService:
    """Business logic for goal card management."""

    def __init__(
        self, goal_repo: GoalCardRepository, settings_repo: SettingsRepository
    ) -> None:
        self._goal_repo = goal_repo
        self._settings_repo = settings_repo

    async def get_all(self, user_id: str) -> list[GoalCardResponse]:
        """Get all goal cards for a user."""
        await self.bootstrap_defaults(user_id)
        goals = await self._goal_repo.find_all_by_user(user_id)
        goals.sort(key=lambda item: (item.sort_order, item.created_at))
        return [_goal_to_response(goal) for goal in goals]

    async def get_by_id(self, user_id: str, goal_id: str) -> GoalCardResponse:
        """Get a goal card by ID."""
        goal = await self._goal_repo.find_by_id_and_user(user_id, goal_id)
        if goal is None:
            raise GoalCardNotFoundError(err.ERR_GOAL_NOT_FOUND)
        return _goal_to_response(goal)

    async def create(
        self, user_id: str, payload: GoalCardCreateRequest
    ) -> GoalCardResponse:
        """Create a new goal card."""
        title = payload.title.strip()
        if not title:
            raise GoalCardValidationError(err.ERR_GOAL_INVALID)

        goal_items = _normalize_goal_items(payload.goal_items)
        if not goal_items and title.lower() != "---- life":
            raise GoalCardValidationError(err.ERR_GOAL_ITEMS_REQUIRED)

        sort_order = (
            payload.sort_order
            if payload.sort_order is not None
            else await self._goal_repo.next_sort_order(user_id)
        )

        goal = GoalCardInDB(
            user_id=user_id,
            title=title,
            goal_items=goal_items,
            sort_order=sort_order,
        )
        created = await self._goal_repo.create(goal)
        logger.info(log.LOG_GOAL_CREATED, str(created.id))
        return _goal_to_response(created)

    async def update(
        self, user_id: str, goal_id: str, payload: GoalCardUpdateRequest
    ) -> GoalCardResponse:
        """Update an existing goal card."""
        goal = await self._goal_repo.find_by_id_and_user(user_id, goal_id)
        if goal is None:
            raise GoalCardNotFoundError(err.ERR_GOAL_NOT_FOUND)

        update_data = payload.model_dump(exclude_unset=True)
        if "title" in update_data and update_data["title"] is not None:
            update_data["title"] = update_data["title"].strip()
            if not update_data["title"]:
                raise GoalCardValidationError(err.ERR_GOAL_INVALID)

        if "goal_items" in update_data and update_data["goal_items"] is not None:
            update_data["goal_items"] = _normalize_goal_items(update_data["goal_items"])

        if not update_data:
            return _goal_to_response(goal)

        update_data["updated_at"] = datetime.now(timezone.utc)
        updated = await self._goal_repo.update(goal_id, update_data)
        if updated is None:
            raise GoalCardNotFoundError(err.ERR_GOAL_NOT_FOUND)
        logger.info(log.LOG_GOAL_UPDATED, goal_id)
        return _goal_to_response(updated)

    async def delete(self, user_id: str, goal_id: str) -> None:
        """Delete a goal card."""
        goal = await self._goal_repo.find_by_id_and_user(user_id, goal_id)
        if goal is None:
            raise GoalCardNotFoundError(err.ERR_GOAL_NOT_FOUND)
        deleted = await self._goal_repo.delete(goal_id)
        if not deleted:
            raise GoalCardNotFoundError(err.ERR_GOAL_NOT_FOUND)
        logger.info(log.LOG_GOAL_DELETED, goal_id)

    async def bootstrap_defaults(self, user_id: str) -> int:
        """Seed default goal cards for a user if none exist."""
        settings = await self._settings_repo.find_by_user_id(user_id)
        if settings is not None and settings.goals_seeded:
            return 0

        existing_count = await self._goal_repo.count_by_user(user_id)
        if existing_count > 0:
            if settings is None:
                settings = await self._settings_repo.upsert(user_id)
            settings.goals_seeded = True
            await settings.save()
            return 0

        if not _SEED_DATA_FILE.exists():
            logger.warning("Goals seed file missing: %s", _SEED_DATA_FILE)
            return 0

        raw_data = json.loads(_SEED_DATA_FILE.read_text(encoding="utf-8"))
        goal_cards = raw_data.get("goal_cards", [])
        created_count = 0

        for item in goal_cards:
            goal = GoalCardInDB(
                user_id=user_id,
                title=str(item.get("title", "")).strip(),
                goal_items=_normalize_goal_items(item.get("goal_items", [])),
                sort_order=int(item.get("sort_order", created_count)),
            )
            if not goal.title:
                continue
            await self._goal_repo.create(goal)
            created_count += 1

        settings = settings or await self._settings_repo.upsert(user_id)
        settings.goals_seeded = True
        await settings.save()
        logger.info(log.LOG_GOAL_BOOTSTRAPPED, user_id)
        return created_count
