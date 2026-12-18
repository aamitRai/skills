"""Lessons learned API routes."""

from fastapi import APIRouter, Depends, status

from app.controllers.lessons_learned_controller import LessonLearnedController
from app.dependencies import get_lesson_learned_controller
from app.middleware.auth_middleware import get_current_user_id
from app.schemas.lessons_learned_schemas import (
    LessonLearnedCreateRequest,
    LessonLearnedResponse,
    LessonLearnedUpdateRequest,
)

router = APIRouter(prefix="/api/lessons-learned", tags=["lessons-learned"])


@router.get(
    "/",
    response_model=list[LessonLearnedResponse],
    status_code=status.HTTP_200_OK,
)
async def list_lessons(
    user_id: str = Depends(get_current_user_id),
    controller: LessonLearnedController = Depends(get_lesson_learned_controller),
) -> list[LessonLearnedResponse]:
    return await controller.list_all(user_id)


@router.get(
    "/{lesson_id}",
    response_model=LessonLearnedResponse,
    status_code=status.HTTP_200_OK,
)
async def get_lesson(
    lesson_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: LessonLearnedController = Depends(get_lesson_learned_controller),
) -> LessonLearnedResponse:
    return await controller.get_by_id(user_id, lesson_id)


@router.post(
    "/",
    response_model=LessonLearnedResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_lesson(
    payload: LessonLearnedCreateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: LessonLearnedController = Depends(get_lesson_learned_controller),
) -> LessonLearnedResponse:
    return await controller.create(user_id, payload)


@router.patch(
    "/{lesson_id}",
    response_model=LessonLearnedResponse,
    status_code=status.HTTP_200_OK,
)
async def update_lesson(
    lesson_id: str,
    payload: LessonLearnedUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: LessonLearnedController = Depends(get_lesson_learned_controller),
) -> LessonLearnedResponse:
    return await controller.update(user_id, lesson_id, payload)


@router.delete("/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesson(
    lesson_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: LessonLearnedController = Depends(get_lesson_learned_controller),
) -> None:
    await controller.delete(user_id, lesson_id)

