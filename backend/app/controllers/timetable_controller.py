"""Timetable controller — HTTP-level handling for timetable endpoints."""

from fastapi import status
from fastapi.responses import Response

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
from app.services.timetable_service import TimetableService


class TimetableController:
    """Controller for timetable endpoints."""

    def __init__(self, service: TimetableService) -> None:
        self._service = service

    async def list_templates(self, user_id: str) -> list[TimetableTemplateResponse]:
        """GET /templates — List templates."""
        return await self._service.list_templates(user_id)

    async def get_template(
        self, user_id: str, template_id: str
    ) -> TimetableTemplateResponse:
        """GET /templates/{template_id} — Get a template."""
        return await self._service.get_template(user_id, template_id)

    async def create_template(
        self, user_id: str, payload: TimetableTemplateCreateRequest
    ) -> TimetableTemplateResponse:
        """POST /templates — Create a template."""
        return await self._service.create_template(user_id, payload)

    async def update_template(
        self,
        user_id: str,
        template_id: str,
        payload: TimetableTemplateUpdateRequest,
    ) -> TimetableTemplateResponse:
        """PATCH /templates/{template_id} — Update a template."""
        return await self._service.update_template(user_id, template_id, payload)

    async def delete_template(self, user_id: str, template_id: str) -> Response:
        """DELETE /templates/{template_id} — Delete a template."""
        await self._service.delete_template(user_id, template_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    async def get_task(self, user_id: str, task_id: str) -> TimetableTaskResponse:
        """GET /tasks/{task_id} — Get a task."""
        return await self._service.get_task(user_id, task_id)

    async def create_task(
        self, user_id: str, payload: TimetableTaskCreateRequest
    ) -> TimetableTaskResponse:
        """POST /tasks — Create a task."""
        return await self._service.create_task(user_id, payload)

    async def update_task(
        self, user_id: str, task_id: str, payload: TimetableTaskUpdateRequest
    ) -> TimetableTaskResponse:
        """PUT /tasks/{task_id} — Update a task."""
        return await self._service.update_task(user_id, task_id, payload)

    async def delete_task(self, user_id: str, task_id: str) -> Response:
        """DELETE /tasks/{task_id} — Delete a task."""
        await self._service.delete_task(user_id, task_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    async def get_today(self, user_id: str) -> TodayScheduleResponse:
        """GET /timetable/today — Get today's schedule."""
        return await self._service.get_today_schedule(user_id)

    async def get_week(self, user_id: str) -> WeekScheduleResponse:
        """GET /timetable/week — Get weekly schedule."""
        return await self._service.get_week_schedule(user_id)

    async def detach_day(self, user_id: str, day_of_week: str) -> ScheduleDayResponse:
        """POST /days/{day}/detach — Detach a weekday from its template."""
        return await self._service.detach_day(user_id, day_of_week)

    async def reattach_day(
        self, user_id: str, day_of_week: str
    ) -> ScheduleDayResponse:
        """POST /days/{day}/reattach — Reconnect a custom day to its template."""
        return await self._service.reattach_day(user_id, day_of_week)
