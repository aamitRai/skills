"""Life rule service."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.constants import error_messages as err
from app.constants import log_messages as log
from app.exceptions.app_exceptions import LifeRuleNotFoundError, LifeRuleValidationError
from app.models.life_rules import LifeRuleInDB
from app.repositories.life_rules_repository import LifeRuleRepository
from app.repositories.settings_repository import SettingsRepository
from app.schemas.life_rules_schemas import (
    LifeRuleCreateRequest,
    LifeRuleResponse,
    LifeRuleUpdateRequest,
)

logger = logging.getLogger(__name__)

_SEED_DATA_FILE = Path(__file__).parents[1] / "data" / "life-rules.json"
_DEFAULT_CATEGORIES = {
    "discipline": "Discipline",
    "mindset": "Mindset",
    "career": "Career",
    "health": "Health",
    "money": "Money",
    "relationships": "Relationships",
    "time": "Time",
}


def _normalize_text(value: str | None) -> str:
    return (value or "").strip()


def _normalize_category(value: str | None) -> str:
    return _DEFAULT_CATEGORIES.get(_normalize_text(value).lower(), _normalize_text(value))


def _rule_to_response(rule: LifeRuleInDB) -> LifeRuleResponse:
    return LifeRuleResponse(
        id=str(rule.id),
        user_id=rule.user_id,
        title=rule.title,
        description=rule.description,
        category=rule.category,
        sort_order=rule.sort_order,
        created_at=rule.created_at,
        updated_at=rule.updated_at,
    )


class LifeRuleService:
    """Business logic for life rule management."""

    def __init__(
        self, rule_repo: LifeRuleRepository, settings_repo: SettingsRepository
    ) -> None:
        self._rule_repo = rule_repo
        self._settings_repo = settings_repo

    async def get_all(self, user_id: str) -> list[LifeRuleResponse]:
        await self.bootstrap_defaults(user_id)
        rules = await self._rule_repo.find_all_by_user(user_id)
        rules.sort(key=lambda item: (item.sort_order, item.created_at))
        return [_rule_to_response(rule) for rule in rules]

    async def get_by_id(self, user_id: str, rule_id: str) -> LifeRuleResponse:
        rule = await self._rule_repo.find_by_id_and_user(user_id, rule_id)
        if rule is None:
            raise LifeRuleNotFoundError(err.ERR_LIFE_RULE_NOT_FOUND)
        return _rule_to_response(rule)

    async def create(
        self, user_id: str, payload: LifeRuleCreateRequest
    ) -> LifeRuleResponse:
        title = _normalize_text(payload.title)
        description = _normalize_text(payload.description)
        category = _normalize_category(payload.category)
        if not title or not description:
            raise LifeRuleValidationError(err.ERR_LIFE_RULE_INVALID)

        sort_order = (
            payload.sort_order
            if payload.sort_order is not None
            else await self._rule_repo.next_sort_order(user_id)
        )

        rule = LifeRuleInDB(
            user_id=user_id,
            title=title,
            description=description,
            category=category,
            sort_order=sort_order,
        )
        created = await self._rule_repo.create(rule)
        logger.info(log.LOG_LIFE_RULE_CREATED, str(created.id))
        return _rule_to_response(created)

    async def update(
        self, user_id: str, rule_id: str, payload: LifeRuleUpdateRequest
    ) -> LifeRuleResponse:
        rule = await self._rule_repo.find_by_id_and_user(user_id, rule_id)
        if rule is None:
            raise LifeRuleNotFoundError(err.ERR_LIFE_RULE_NOT_FOUND)

        update_data = payload.model_dump(exclude_unset=True)
        if "title" in update_data and update_data["title"] is not None:
            update_data["title"] = _normalize_text(update_data["title"])
            if not update_data["title"]:
                raise LifeRuleValidationError(err.ERR_LIFE_RULE_INVALID)
        if "description" in update_data and update_data["description"] is not None:
            update_data["description"] = _normalize_text(update_data["description"])
            if not update_data["description"]:
                raise LifeRuleValidationError(err.ERR_LIFE_RULE_INVALID)
        if "category" in update_data and update_data["category"] is not None:
            update_data["category"] = _normalize_category(update_data["category"])

        if not update_data:
            return _rule_to_response(rule)

        update_data["updated_at"] = datetime.now(timezone.utc)
        updated = await self._rule_repo.update(rule_id, update_data)
        if updated is None:
            raise LifeRuleNotFoundError(err.ERR_LIFE_RULE_NOT_FOUND)
        logger.info(log.LOG_LIFE_RULE_UPDATED, rule_id)
        return _rule_to_response(updated)

    async def delete(self, user_id: str, rule_id: str) -> None:
        rule = await self._rule_repo.find_by_id_and_user(user_id, rule_id)
        if rule is None:
            raise LifeRuleNotFoundError(err.ERR_LIFE_RULE_NOT_FOUND)
        deleted = await self._rule_repo.delete(rule_id)
        if not deleted:
            raise LifeRuleNotFoundError(err.ERR_LIFE_RULE_NOT_FOUND)
        logger.info(log.LOG_LIFE_RULE_DELETED, rule_id)

    async def bootstrap_defaults(self, user_id: str) -> int:
        settings = await self._settings_repo.find_by_user_id(user_id)
        if settings is not None and settings.life_rules_seeded:
            return 0

        existing_count = len(await self._rule_repo.find_all_by_user(user_id))
        if existing_count > 0:
            if settings is None:
                settings = await self._settings_repo.upsert(user_id)
            settings.life_rules_seeded = True
            await settings.save()
            return 0

        if not _SEED_DATA_FILE.exists():
            logger.warning("Life rules seed file missing: %s", _SEED_DATA_FILE)
            return 0

        raw_data = json.loads(_SEED_DATA_FILE.read_text(encoding="utf-8"))
        rules_data = raw_data.get("rules", [])
        created_count = 0

        for item in rules_data:
            title = _normalize_text(item.get("title"))
            description = _normalize_text(item.get("description"))
            if not title or not description:
                continue
            rule = LifeRuleInDB(
                user_id=user_id,
                title=title,
                description=description,
                category=_normalize_category(item.get("category")),
                sort_order=int(item.get("sort_order", created_count)),
            )
            await self._rule_repo.create(rule)
            created_count += 1

        settings = settings or await self._settings_repo.upsert(user_id)
        settings.life_rules_seeded = True
        await settings.save()
        logger.info(log.LOG_LIFE_RULE_BOOTSTRAPPED, user_id)
        return created_count

