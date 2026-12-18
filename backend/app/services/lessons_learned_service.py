"""Lessons learned service."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from app.constants import error_messages as err
from app.constants import log_messages as log
from app.exceptions.app_exceptions import (
    LessonLearnedNotFoundError,
    LessonLearnedValidationError,
)
from app.models.lessons_learned import LessonLearnedInDB
from app.repositories.lessons_learned_repository import LessonLearnedRepository
from app.repositories.settings_repository import SettingsRepository
from app.schemas.lessons_learned_schemas import (
    LessonLearnedCreateRequest,
    LessonLearnedResponse,
    LessonLearnedUpdateRequest,
)

logger = logging.getLogger(__name__)

_SEED_DATA_FILE = Path(__file__).parents[1] / "data" / "lessons-learned.json"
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


def _lesson_to_response(lesson: LessonLearnedInDB) -> LessonLearnedResponse:
    return LessonLearnedResponse(
        id=str(lesson.id),
        user_id=lesson.user_id,
        title=lesson.title,
        experience=lesson.experience,
        lesson=lesson.lesson,
        category=lesson.category,
        experienced_at=lesson.experienced_at,
        created_at=lesson.created_at,
        updated_at=lesson.updated_at,
    )


class LessonLearnedService:
    """Business logic for lessons learned management."""

    def __init__(
        self, lesson_repo: LessonLearnedRepository, settings_repo: SettingsRepository
    ) -> None:
        self._lesson_repo = lesson_repo
        self._settings_repo = settings_repo

    async def get_all(self, user_id: str) -> list[LessonLearnedResponse]:
        await self.bootstrap_defaults(user_id)
        lessons = await self._lesson_repo.find_all_by_user(user_id)
        lessons.sort(
            key=lambda item: (
                item.experienced_at is None,
                item.experienced_at or datetime.min.date(),
                item.created_at,
            ),
            reverse=True,
        )
        return [_lesson_to_response(lesson) for lesson in lessons]

    async def get_by_id(self, user_id: str, lesson_id: str) -> LessonLearnedResponse:
        lesson = await self._lesson_repo.find_by_id_and_user(user_id, lesson_id)
        if lesson is None:
            raise LessonLearnedNotFoundError(err.ERR_LESSON_NOT_FOUND)
        return _lesson_to_response(lesson)

    async def create(
        self, user_id: str, payload: LessonLearnedCreateRequest
    ) -> LessonLearnedResponse:
        title = _normalize_text(payload.title)
        experience = _normalize_text(payload.experience)
        lesson_text = _normalize_text(payload.lesson)
        category = _normalize_category(payload.category)
        if not title or not experience or not lesson_text:
            raise LessonLearnedValidationError(err.ERR_LESSON_INVALID)

        lesson = LessonLearnedInDB(
            user_id=user_id,
            title=title,
            experience=experience,
            lesson=lesson_text,
            category=category,
            experienced_at=payload.experienced_at,
        )
        created = await self._lesson_repo.create(lesson)
        logger.info(log.LOG_LESSON_CREATED, str(created.id))
        return _lesson_to_response(created)

    async def update(
        self, user_id: str, lesson_id: str, payload: LessonLearnedUpdateRequest
    ) -> LessonLearnedResponse:
        lesson = await self._lesson_repo.find_by_id_and_user(user_id, lesson_id)
        if lesson is None:
            raise LessonLearnedNotFoundError(err.ERR_LESSON_NOT_FOUND)

        update_data = payload.model_dump(exclude_unset=True)
        if "title" in update_data and update_data["title"] is not None:
            update_data["title"] = _normalize_text(update_data["title"])
            if not update_data["title"]:
                raise LessonLearnedValidationError(err.ERR_LESSON_INVALID)
        if "experience" in update_data and update_data["experience"] is not None:
            update_data["experience"] = _normalize_text(update_data["experience"])
            if not update_data["experience"]:
                raise LessonLearnedValidationError(err.ERR_LESSON_INVALID)
        if "lesson" in update_data and update_data["lesson"] is not None:
            update_data["lesson"] = _normalize_text(update_data["lesson"])
            if not update_data["lesson"]:
                raise LessonLearnedValidationError(err.ERR_LESSON_INVALID)
        if "category" in update_data and update_data["category"] is not None:
            update_data["category"] = _normalize_category(update_data["category"])

        if not update_data:
            return _lesson_to_response(lesson)

        update_data["updated_at"] = datetime.now(timezone.utc)
        updated = await self._lesson_repo.update(lesson_id, update_data)
        if updated is None:
            raise LessonLearnedNotFoundError(err.ERR_LESSON_NOT_FOUND)
        logger.info(log.LOG_LESSON_UPDATED, lesson_id)
        return _lesson_to_response(updated)

    async def delete(self, user_id: str, lesson_id: str) -> None:
        lesson = await self._lesson_repo.find_by_id_and_user(user_id, lesson_id)
        if lesson is None:
            raise LessonLearnedNotFoundError(err.ERR_LESSON_NOT_FOUND)
        deleted = await self._lesson_repo.delete(lesson_id)
        if not deleted:
            raise LessonLearnedNotFoundError(err.ERR_LESSON_NOT_FOUND)
        logger.info(log.LOG_LESSON_DELETED, lesson_id)

    async def bootstrap_defaults(self, user_id: str) -> int:
        settings = await self._settings_repo.find_by_user_id(user_id)
        if settings is not None and settings.lessons_learned_seeded:
            return 0

        existing_count = len(await self._lesson_repo.find_all_by_user(user_id))
        if existing_count > 0:
            if settings is None:
                settings = await self._settings_repo.upsert(user_id)
            settings.lessons_learned_seeded = True
            await settings.save()
            return 0

        if not _SEED_DATA_FILE.exists():
            logger.warning("Lessons learned seed file missing: %s", _SEED_DATA_FILE)
            settings = settings or await self._settings_repo.upsert(user_id)
            settings.lessons_learned_seeded = True
            await settings.save()
            return 0

        raw_data = json.loads(_SEED_DATA_FILE.read_text(encoding="utf-8"))
        lessons_data = raw_data.get("lessons", [])
        created_count = 0
        for item in lessons_data:
            title = _normalize_text(item.get("title"))
            experience = _normalize_text(item.get("experience"))
            lesson_text = _normalize_text(item.get("lesson"))
            if not title or not experience or not lesson_text:
                continue
            lesson = LessonLearnedInDB(
                user_id=user_id,
                title=title,
                experience=experience,
                lesson=lesson_text,
                category=_normalize_category(item.get("category")),
                experienced_at=item.get("experienced_at"),
            )
            await self._lesson_repo.create(lesson)
            created_count += 1

        settings = settings or await self._settings_repo.upsert(user_id)
        settings.lessons_learned_seeded = True
        await settings.save()
        logger.info(log.LOG_LESSON_BOOTSTRAPPED, user_id)
        return created_count

