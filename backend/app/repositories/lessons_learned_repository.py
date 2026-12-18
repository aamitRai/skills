"""Lessons learned repository - Beanie async data access."""

import logging

from app.models.lessons_learned import LessonLearned

logger = logging.getLogger(__name__)


class LessonLearnedRepository:
    """Data access layer for lesson learned documents."""

    async def find_all_by_user(self, user_id: str) -> list[LessonLearned]:
        return await LessonLearned.find(LessonLearned.user_id == user_id).to_list()

    async def find_by_id(self, lesson_id: str) -> LessonLearned | None:
        return await LessonLearned.get(lesson_id)

    async def find_by_id_and_user(
        self, user_id: str, lesson_id: str
    ) -> LessonLearned | None:
        lesson = await LessonLearned.get(lesson_id)
        if lesson is None or lesson.user_id != user_id:
            return None
        return lesson

    async def create(self, lesson: LessonLearned) -> LessonLearned:
        await lesson.create()
        logger.info("Lesson learned created", extra={"lesson_id": str(lesson.id)})
        return lesson

    async def update(self, lesson_id: str, update_data: dict) -> LessonLearned | None:
        lesson = await self.find_by_id(lesson_id)
        if lesson is None:
            return None
        for key, value in update_data.items():
            setattr(lesson, key, value)
        await lesson.save()
        return lesson

    async def delete(self, lesson_id: str) -> bool:
        lesson = await self.find_by_id(lesson_id)
        if lesson is None:
            return False
        await lesson.delete()
        logger.info("Lesson learned deleted", extra={"lesson_id": lesson_id})
        return True

