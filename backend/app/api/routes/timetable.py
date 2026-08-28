"""Timetable API routes."""

from fastapi import APIRouter, Depends, status

from app.controllers.timetable_controller import TimetableController
from app.dependencies import get_timetable_controller
from app.schemas.timetable_schemas import (
    ScheduleDayResponse,
    TimetableTaskCreateRequest,
    TimetableTaskResponse,
    TimetableTaskUpdateRequest,
    TimetableTemplateCreateRequest,
    TimetableTemplateResponse,
    TimetableTemplateUpdateRequest,
    TodayScheduleResponse,
    WeekScheduleResponse,
)
from app.middleware.auth_middleware import get_current_user_id

router = APIRouter(prefix="/api", tags=["timetable"])


@router.get("/templates", response_model=list[TimetableTemplateResponse])
async def list_templates(
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> list[TimetableTemplateResponse]:
    """List timetable templates."""
    return await controller.list_templates(user_id)


@router.post("/templates", response_model=TimetableTemplateResponse)
async def create_template(
    payload: TimetableTemplateCreateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTemplateResponse:
    """Create a timetable template."""
    return await controller.create_template(user_id, payload)


@router.get("/templates/{template_id}", response_model=TimetableTemplateResponse)
async def get_template(
    template_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTemplateResponse:
    """Get a timetable template by ID."""
    return await controller.get_template(user_id, template_id)


@router.patch("/templates/{template_id}", response_model=TimetableTemplateResponse)
async def update_template(
    template_id: str,
    payload: TimetableTemplateUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTemplateResponse:
    """Update a timetable template."""
    return await controller.update_template(user_id, template_id, payload)


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_template(
    template_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> None:
    """Delete a timetable template."""
    await controller.delete_template(user_id, template_id)


@router.get("/tasks/{task_id}", response_model=TimetableTaskResponse)
async def get_task(
    task_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTaskResponse:
    """Get a timetable task by ID."""
    return await controller.get_task(user_id, task_id)


@router.post("/tasks", response_model=TimetableTaskResponse)
async def create_task(
    payload: TimetableTaskCreateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTaskResponse:
    """Create a timetable task."""
    return await controller.create_task(user_id, payload)


@router.put("/tasks/{task_id}", response_model=TimetableTaskResponse)
async def update_task(
    task_id: str,
    payload: TimetableTaskUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TimetableTaskResponse:
    """Update a timetable task."""
    return await controller.update_task(user_id, task_id, payload)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> None:
    """Delete a timetable task."""
    await controller.delete_task(user_id, task_id)


@router.get("/timetable/today", response_model=TodayScheduleResponse)
async def get_today_schedule(
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> TodayScheduleResponse:
    """Get today's timetable schedule."""
    return await controller.get_today(user_id)


@router.get("/timetable/week", response_model=WeekScheduleResponse)
async def get_week_schedule(
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> WeekScheduleResponse:
    """Get the weekly timetable schedule."""
    return await controller.get_week(user_id)


@router.post("/days/{day_of_week}/detach", response_model=ScheduleDayResponse)
async def detach_day(
    day_of_week: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> ScheduleDayResponse:
    """Detach a day from its linked template."""
    return await controller.detach_day(user_id, day_of_week)


@router.post("/days/{day_of_week}/reattach", response_model=ScheduleDayResponse)
async def reattach_day(
    day_of_week: str,
    user_id: str = Depends(get_current_user_id),
    controller: TimetableController = Depends(get_timetable_controller),
) -> ScheduleDayResponse:
    """Reattach a custom day to its default template."""
    return await controller.reattach_day(user_id, day_of_week)
