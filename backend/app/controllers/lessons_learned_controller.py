"""Lessons learned controller - HTTP-level handling for lesson endpoints."""

from fastapi import status
from fastapi.responses import Response

from app.schemas.lessons_learned_schemas import (
    LessonLearnedCreateRequest,
    LessonLearnedResponse,
    LessonLearnedUpdateRequest,
)
from app.services.lessons_learned_service import LessonLearnedService


class LessonLearnedController:
    """Controller for lessons learned endpoints."""

    def __init__(self, service: LessonLearnedService) -> None:
        self._service = service

    async def list_all(self, user_id: str) -> list[LessonLearnedResponse]:
        return await self._service.get_all(user_id)

    async def get_by_id(self, user_id: str, lesson_id: str) -> LessonLearnedResponse:
        return await self._service.get_by_id(user_id, lesson_id)

    async def create(
        self, user_id: str, payload: LessonLearnedCreateRequest
    ) -> LessonLearnedResponse:
        return await self._service.create(user_id, payload)

    async def update(
        self, user_id: str, lesson_id: str, payload: LessonLearnedUpdateRequest
    ) -> LessonLearnedResponse:
        return await self._service.update(user_id, lesson_id, payload)

    async def delete(self, user_id: str, lesson_id: str) -> Response:
        await self._service.delete(user_id, lesson_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

