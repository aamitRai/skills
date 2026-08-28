"""Timetable service."""

import logging
from datetime import datetime, timezone

from app.constants import error_messages as err
from app.constants import log_messages as log
from app.constants.timetable_constants import (
    DAY_ORDER,
    WEEKDAY_DAYS,
    WEEKDAY_TEMPLATE_NAME,
    WEEKDAY_TEMPLATE_TASKS,
    WEEKDAY_TEMPLATE_TYPE,
    WEEKEND_TEMPLATE_NAME,
    WEEKEND_TEMPLATE_TASKS,
    WEEKEND_TEMPLATE_TYPE,
)
from app.exceptions.app_exceptions import (
    DuplicateError,
    TimetableDayNotFoundError,
    TimetableScheduleNotFoundError,
    TimetableTaskNotFoundError,
    TimetableTemplateNotFoundError,
    TimetableValidationError,
)
from app.models.timetable import (
    CustomScheduleInDB,
    TimetableScheduleDayInDB,
    TimetableTaskInDB,
    TimetableTemplateInDB,
)
from app.repositories.timetable_repository import TimetableRepository
from app.schemas.timetable_schemas import (
    CustomScheduleSummary,
    ScheduleDayResponse,
    TimetableTaskCreateRequest,
    TimetableTaskResponse,
    TimetableTaskUpdateRequest,
    TimetableTemplateCreateRequest,
    TimetableTemplateResponse,
    TimetableTemplateSummary,
    TimetableTemplateUpdateRequest,
    TodayScheduleResponse,
    WeekScheduleResponse,
)

logger = logging.getLogger(__name__)


def _normalize_day_of_week(day_of_week: str) -> str:
    """Normalize and validate weekday values."""
    normalized = day_of_week.strip().title()
    if normalized not in DAY_ORDER:
        raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)
    return normalized


def _time_to_minutes(time_value: str) -> int:
    """Convert a HH:MM string to minutes since midnight."""
    try:
        hours_str, minutes_str = time_value.split(":", 1)
        hours = int(hours_str)
        minutes = int(minutes_str)
    except ValueError as exc:
        raise TimetableValidationError(err.ERR_TIMETABLE_INVALID) from exc

    if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
        raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)
    return hours * 60 + minutes


def _calculate_duration_minutes(start_time: str, end_time: str) -> int:
    """Calculate a task duration, including overnight spans."""
    start_minutes = _time_to_minutes(start_time)
    end_minutes = _time_to_minutes(end_time)
    if end_minutes <= start_minutes:
        end_minutes += 24 * 60
    return end_minutes - start_minutes


def _task_sort_key(task: TimetableTaskInDB) -> tuple[int, int, datetime]:
    """Sort tasks by explicit order and start time."""
    return (
        task.sort_order,
        _time_to_minutes(task.start_time),
        task.created_at,
    )


def _task_to_response(task: TimetableTaskInDB) -> TimetableTaskResponse:
    """Convert a task document to a response model."""
    return TimetableTaskResponse(
        id=str(task.id),
        user_id=task.user_id,
        template_id=task.template_id,
        custom_schedule_id=task.custom_schedule_id,
        title=task.title,
        emoji=task.emoji,
        category_id=task.category_id,
        description=task.description,
        start_time=task.start_time,
        end_time=task.end_time,
        duration_minutes=task.duration_minutes,
        priority=task.priority,
        color=task.color,
        sort_order=task.sort_order,
        is_active=task.is_active,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def _template_summary(template: TimetableTemplateInDB) -> TimetableTemplateSummary:
    """Convert a template document to a compact summary."""
    return TimetableTemplateSummary(
        id=str(template.id),
        name=template.name,
        template_type=template.template_type,  # type: ignore[arg-type]
        is_default=template.is_default,
    )


def _custom_schedule_summary(
    custom_schedule: CustomScheduleInDB,
) -> CustomScheduleSummary:
    """Convert a custom schedule document to a compact summary."""
    return CustomScheduleSummary(
        id=str(custom_schedule.id),
        day_of_week=custom_schedule.day_of_week,  # type: ignore[arg-type]
        name=custom_schedule.name,
        source_template_id=custom_schedule.source_template_id,
    )


def _task_intervals(task: TimetableTaskInDB) -> list[tuple[int, int]]:
    """Return the intervals a repeating task occupies on a 48-hour axis."""
    start_minutes = _time_to_minutes(task.start_time)
    end_minutes = _time_to_minutes(task.end_time)
    if end_minutes <= start_minutes:
        end_minutes += 24 * 60
    return [
        (start_minutes, end_minutes),
        (start_minutes + 24 * 60, end_minutes + 24 * 60),
    ]


def _intervals_overlap(
    left: tuple[int, int],
    right: tuple[int, int],
) -> bool:
    """Return True when two intervals overlap."""
    return max(left[0], right[0]) < min(left[1], right[1])


class TimetableService:
    """Business logic for timetable templates, tasks, and weekly schedules."""

    def __init__(self, timetable_repo: TimetableRepository) -> None:
        self._timetable_repo = timetable_repo

    async def list_templates(self, user_id: str) -> list[TimetableTemplateResponse]:
        """List all templates for a user."""
        await self._ensure_default_schedule(user_id)
        templates = await self._timetable_repo.find_templates_by_user(user_id)
        templates.sort(key=lambda item: (item.template_type, item.name))
        return [
            await self._build_template_response(user_id, template)
            for template in templates
        ]

    async def get_template(
        self, user_id: str, template_id: str
    ) -> TimetableTemplateResponse:
        """Get one template with nested tasks."""
        template = await self._timetable_repo.find_template_by_id_and_user(
            user_id, template_id
        )
        if template is None:
            raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)
        return await self._build_template_response(user_id, template)

    async def create_template(
        self, user_id: str, payload: TimetableTemplateCreateRequest
    ) -> TimetableTemplateResponse:
        """Create a new template."""
        existing = await self._timetable_repo.find_template_by_name_and_user(
            user_id, payload.name
        )
        if existing is not None:
            raise DuplicateError(err.ERR_TIMETABLE_TEMPLATE_DUPLICATE)

        template = TimetableTemplateInDB(
            user_id=user_id,
            name=payload.name,
            template_type=payload.template_type,
            is_default=payload.is_default,
        )
        created = await self._timetable_repo.create_template(template)
        logger.info(log.LOG_TIMETABLE_TEMPLATE_CREATED, str(created.id))
        return await self._build_template_response(user_id, created)

    async def update_template(
        self,
        user_id: str,
        template_id: str,
        payload: TimetableTemplateUpdateRequest,
    ) -> TimetableTemplateResponse:
        """Update an existing template."""
        template = await self._timetable_repo.find_template_by_id_and_user(
            user_id, template_id
        )
        if template is None:
            raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)

        update_data = payload.model_dump(exclude_unset=True)
        if "name" in update_data:
            existing = await self._timetable_repo.find_template_by_name_and_user(
                user_id, update_data["name"]
            )
            if existing is not None and str(existing.id) != template_id:
                raise DuplicateError(err.ERR_TIMETABLE_TEMPLATE_DUPLICATE)

        if not update_data:
            return await self._build_template_response(user_id, template)

        updated = await self._timetable_repo.update_template(template_id, update_data)
        if updated is None:
            raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)
        logger.info(log.LOG_TIMETABLE_TEMPLATE_UPDATED, template_id)
        return await self._build_template_response(user_id, updated)

    async def delete_template(self, user_id: str, template_id: str) -> None:
        """Delete a custom template and unlink affected days."""
        template = await self._timetable_repo.find_template_by_id_and_user(
            user_id, template_id
        )
        if template is None:
            raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)
        if template.is_default:
            raise TimetableValidationError(
                "Default timetable templates cannot be deleted"
            )

        await self._timetable_repo.delete_tasks_by_template(user_id, template_id)

        schedule_days = await self._timetable_repo.find_schedule_days_by_user(user_id)
        for schedule_day in schedule_days:
            if schedule_day.template_id != template_id:
                continue
            await self._timetable_repo.update_schedule_day(
                str(schedule_day.id),
                {
                    "template_id": schedule_day.default_template_id,
                    "is_custom": False,
                    "custom_schedule_id": None,
                    "updated_at": datetime.now(timezone.utc),
                },
            )

        deleted = await self._timetable_repo.delete_template(template_id)
        if not deleted:
            raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)
        logger.info(log.LOG_TIMETABLE_TEMPLATE_DELETED, template_id)

    async def get_task(self, user_id: str, task_id: str) -> TimetableTaskResponse:
        """Get a single task."""
        task = await self._timetable_repo.find_task_by_id_and_user(user_id, task_id)
        if task is None:
            raise TimetableTaskNotFoundError(err.ERR_TIMETABLE_TASK_NOT_FOUND)
        return _task_to_response(task)

    async def create_task(
        self, user_id: str, payload: TimetableTaskCreateRequest
    ) -> TimetableTaskResponse:
        """Create a task in a template or custom schedule."""
        template_id, custom_schedule_id = self._validate_task_scope(payload)
        if template_id is not None:
            template = await self._timetable_repo.find_template_by_id_and_user(
                user_id, template_id
            )
            if template is None:
                raise TimetableTemplateNotFoundError(err.ERR_TIMETABLE_TEMPLATE_NOT_FOUND)
            scope_tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_template_id(
                    user_id, template_id
                )
                if task.is_active
            ]
        else:
            custom_schedule = await self._timetable_repo.find_custom_schedule_by_id_and_user(
                user_id, custom_schedule_id or ""
            )
            if custom_schedule is None:
                raise TimetableScheduleNotFoundError(err.ERR_TIMETABLE_SCHEDULE_NOT_FOUND)
            scope_tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_custom_schedule_id(
                    user_id, custom_schedule_id or ""
                )
                if task.is_active
            ]

        duration_minutes = self._resolve_duration(payload.start_time, payload.end_time)
        if (
            payload.duration_minutes is not None
            and payload.duration_minutes != duration_minutes
        ):
            raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)

        sort_order = payload.sort_order
        if sort_order is None:
            sort_order = max((task.sort_order for task in scope_tasks), default=-1) + 1

        candidate = TimetableTaskInDB(
            user_id=user_id,
            template_id=template_id,
            custom_schedule_id=custom_schedule_id,
            title=payload.title,
            emoji=payload.emoji,
            category_id=payload.category_id,
            description=payload.description,
            start_time=payload.start_time,
            end_time=payload.end_time,
            duration_minutes=duration_minutes,
            priority=payload.priority,
            color=payload.color,
            sort_order=sort_order,
            is_active=payload.is_active,
        )

        self._ensure_no_overlap(candidate, scope_tasks)
        created = await self._timetable_repo.create_task(candidate)
        logger.info(log.LOG_TIMETABLE_TASK_CREATED, str(created.id))
        return _task_to_response(created)

    async def update_task(
        self, user_id: str, task_id: str, payload: TimetableTaskUpdateRequest
    ) -> TimetableTaskResponse:
        """Update a task."""
        task = await self._timetable_repo.find_task_by_id_and_user(user_id, task_id)
        if task is None:
            raise TimetableTaskNotFoundError(err.ERR_TIMETABLE_TASK_NOT_FOUND)

        update_data = payload.model_dump(exclude_unset=True)
        scope_template_id, scope_custom_schedule_id = self._resolve_updated_scope(
            task, update_data
        )

        if scope_template_id is not None:
            scope_tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_template_id(
                    user_id, scope_template_id
                )
                if task.is_active
            ]
        else:
            scope_tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_custom_schedule_id(
                    user_id, scope_custom_schedule_id or ""
                )
                if task.is_active
            ]

        candidate = TimetableTaskInDB(
            id=task.id,
            user_id=user_id,
            template_id=scope_template_id,
            custom_schedule_id=scope_custom_schedule_id,
            title=update_data.get("title", task.title),
            emoji=update_data.get("emoji", task.emoji),
            category_id=update_data.get("category_id", task.category_id),
            description=update_data.get("description", task.description),
            start_time=update_data.get("start_time", task.start_time),
            end_time=update_data.get("end_time", task.end_time),
            duration_minutes=update_data.get("duration_minutes", task.duration_minutes),
            priority=update_data.get("priority", task.priority),
            color=update_data.get("color", task.color),
            sort_order=update_data.get("sort_order", task.sort_order),
            is_active=update_data.get("is_active", task.is_active),
            created_at=task.created_at,
            updated_at=datetime.now(timezone.utc),
        )

        resolved_duration = self._resolve_duration(
            candidate.start_time, candidate.end_time
        )
        if (
            candidate.duration_minutes is not None
            and candidate.duration_minutes != resolved_duration
        ):
            raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)
        candidate.duration_minutes = resolved_duration

        self._ensure_no_overlap(candidate, scope_tasks, exclude_task_id=task_id)

        update_data["template_id"] = scope_template_id
        update_data["custom_schedule_id"] = scope_custom_schedule_id
        update_data["duration_minutes"] = resolved_duration
        updated = await self._timetable_repo.update_task(task_id, update_data)
        if updated is None:
            raise TimetableTaskNotFoundError(err.ERR_TIMETABLE_TASK_NOT_FOUND)
        logger.info(log.LOG_TIMETABLE_TASK_UPDATED, task_id)
        return _task_to_response(updated)

    async def delete_task(self, user_id: str, task_id: str) -> None:
        """Delete a task."""
        task = await self._timetable_repo.find_task_by_id_and_user(user_id, task_id)
        if task is None:
            raise TimetableTaskNotFoundError(err.ERR_TIMETABLE_TASK_NOT_FOUND)
        deleted = await self._timetable_repo.delete_task(task_id)
        if not deleted:
            raise TimetableTaskNotFoundError(err.ERR_TIMETABLE_TASK_NOT_FOUND)
        logger.info(log.LOG_TIMETABLE_TASK_DELETED, task_id)

    async def get_week_schedule(self, user_id: str) -> WeekScheduleResponse:
        """Get the weekly schedule view."""
        await self._ensure_default_schedule(user_id)
        day_docs = await self._timetable_repo.find_schedule_days_by_user(user_id)
        day_map = {day.day_of_week: day for day in day_docs}

        days = [
            await self._build_day_response(user_id, day_map[day_name])
            for day_name in DAY_ORDER
            if day_name in day_map
        ]
        return WeekScheduleResponse(days=days)

    async def get_today_schedule(self, user_id: str) -> TodayScheduleResponse:
        """Get the current day's schedule and active task summary."""
        await self._ensure_default_schedule(user_id)
        today_name = datetime.now().astimezone().strftime("%A")
        schedule_day = await self._get_schedule_day_or_raise(user_id, today_name)
        day_response = await self._build_day_response(user_id, schedule_day)
        current_time = datetime.now().astimezone().strftime("%H:%M")
        current_minutes = _time_to_minutes(current_time)
        current_task = self._find_current_task(day_response.tasks, current_minutes)
        next_task = self._find_next_task(day_response.tasks, current_minutes)
        return TodayScheduleResponse(
            **day_response.model_dump(),
            current_time=current_time,
            current_task=current_task,
            next_task=next_task,
        )

    async def detach_day(
        self, user_id: str, day_of_week: str
    ) -> ScheduleDayResponse:
        """Detach a weekday from its linked template."""
        normalized_day = _normalize_day_of_week(day_of_week)
        schedule_day = await self._get_schedule_day_or_raise(user_id, normalized_day)
        if schedule_day.is_custom and schedule_day.custom_schedule_id:
            return await self._build_day_response(user_id, schedule_day)

        template = await self._resolve_template_for_day(user_id, schedule_day)
        template_tasks = [
            task
            for task in await self._timetable_repo.find_tasks_by_template_id(
                user_id, str(template.id)
            )
            if task.is_active
        ]

        custom_schedule = CustomScheduleInDB(
            user_id=user_id,
            day_of_week=normalized_day,
            name=f"{normalized_day} Custom Schedule",
            source_template_id=str(template.id),
        )
        created_custom_schedule = await self._timetable_repo.create_custom_schedule(
            custom_schedule
        )

        for index, task in enumerate(sorted(template_tasks, key=_task_sort_key)):
            cloned_task = TimetableTaskInDB(
                user_id=user_id,
                template_id=None,
                custom_schedule_id=str(created_custom_schedule.id),
                title=task.title,
                emoji=task.emoji,
                category_id=task.category_id,
                description=task.description,
                start_time=task.start_time,
                end_time=task.end_time,
                duration_minutes=task.duration_minutes,
                priority=task.priority,
                color=task.color,
                sort_order=index,
                is_active=task.is_active,
            )
            await self._timetable_repo.create_task(cloned_task)

        updated_day = await self._timetable_repo.update_schedule_day(
            str(schedule_day.id),
            {
                "template_id": str(template.id),
                "is_custom": True,
                "custom_schedule_id": str(created_custom_schedule.id),
                "updated_at": datetime.now(timezone.utc),
            },
        )
        if updated_day is None:
            raise TimetableDayNotFoundError(err.ERR_TIMETABLE_DAY_NOT_FOUND)
        return await self._build_day_response(user_id, updated_day)

    async def reattach_day(
        self, user_id: str, day_of_week: str
    ) -> ScheduleDayResponse:
        """Reattach a custom weekday to its default template."""
        normalized_day = _normalize_day_of_week(day_of_week)
        schedule_day = await self._get_schedule_day_or_raise(user_id, normalized_day)
        if not schedule_day.is_custom:
            return await self._build_day_response(user_id, schedule_day)

        if schedule_day.custom_schedule_id:
            await self._timetable_repo.delete_tasks_by_custom_schedule(
                user_id, schedule_day.custom_schedule_id
            )
            await self._timetable_repo.delete_custom_schedule(
                schedule_day.custom_schedule_id
            )

        fallback_template = await self._fallback_template_for_day(user_id, normalized_day)
        updated_day = await self._timetable_repo.update_schedule_day(
            str(schedule_day.id),
            {
                "template_id": str(fallback_template.id),
                "is_custom": False,
                "custom_schedule_id": None,
                "default_template_id": str(fallback_template.id),
                "updated_at": datetime.now(timezone.utc),
            },
        )
        if updated_day is None:
            raise TimetableDayNotFoundError(err.ERR_TIMETABLE_DAY_NOT_FOUND)
        return await self._build_day_response(user_id, updated_day)

    async def bootstrap_defaults(self, user_id: str) -> dict[str, int]:
        """Ensure the default weekday/weekend schedule exists for a user."""
        result = await self._ensure_default_schedule(user_id)
        logger.info(log.LOG_TIMETABLE_BOOTSTRAPPED, user_id)
        return result

    async def _build_template_response(
        self, user_id: str, template: TimetableTemplateInDB
    ) -> TimetableTemplateResponse:
        """Build a template response with nested tasks."""
        tasks = [
            task
            for task in await self._timetable_repo.find_tasks_by_template_id(
                user_id, str(template.id)
            )
            if task.is_active
        ]
        tasks.sort(key=_task_sort_key)
        return TimetableTemplateResponse(
            id=str(template.id),
            user_id=template.user_id,
            name=template.name,
            template_type=template.template_type,  # type: ignore[arg-type]
            is_default=template.is_default,
            tasks=[_task_to_response(task) for task in tasks],
            created_at=template.created_at,
            updated_at=template.updated_at,
        )

    async def _build_day_response(
        self, user_id: str, schedule_day: TimetableScheduleDayInDB
    ) -> ScheduleDayResponse:
        """Build a schedule-day response."""
        template = await self._resolve_template_for_day(user_id, schedule_day)
        custom_schedule = None
        tasks: list[TimetableTaskInDB]
        if schedule_day.is_custom and schedule_day.custom_schedule_id:
            custom_schedule = await self._timetable_repo.find_custom_schedule_by_id_and_user(
                user_id, schedule_day.custom_schedule_id
            )
            if custom_schedule is None:
                raise TimetableScheduleNotFoundError(
                    err.ERR_TIMETABLE_SCHEDULE_NOT_FOUND
                )
            tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_custom_schedule_id(
                    user_id, schedule_day.custom_schedule_id
                )
                if task.is_active
            ]
        else:
            tasks = [
                task
                for task in await self._timetable_repo.find_tasks_by_template_id(
                    user_id, str(template.id)
                )
                if task.is_active
            ]

        tasks.sort(key=_task_sort_key)
        return ScheduleDayResponse(
            id=str(schedule_day.id),
            user_id=schedule_day.user_id,
            day_of_week=schedule_day.day_of_week,  # type: ignore[arg-type]
            template_id=schedule_day.template_id,
            default_template_id=schedule_day.default_template_id,
            is_custom=schedule_day.is_custom,
            custom_schedule_id=schedule_day.custom_schedule_id,
            template=_template_summary(template),
            custom_schedule=(
                _custom_schedule_summary(custom_schedule) if custom_schedule else None
            ),
            tasks=[_task_to_response(task) for task in tasks],
            created_at=schedule_day.created_at,
            updated_at=schedule_day.updated_at,
        )

    async def _ensure_default_schedule(
        self, user_id: str
    ) -> dict[str, int]:
        """Create the default templates and schedule-day links when missing."""
        templates_created = 0
        days_created = 0
        tasks_created = 0

        weekday_template = await self._ensure_default_template(
            user_id,
            WEEKDAY_TEMPLATE_NAME,
            WEEKDAY_TEMPLATE_TYPE,
            WEEKDAY_TEMPLATE_TASKS,
        )
        if weekday_template["created"]:
            templates_created += 1
            tasks_created += weekday_template["tasks_created"]
        else:
            tasks_created += weekday_template["tasks_created"]

        weekend_template = await self._ensure_default_template(
            user_id,
            WEEKEND_TEMPLATE_NAME,
            WEEKEND_TEMPLATE_TYPE,
            WEEKEND_TEMPLATE_TASKS,
        )
        if weekend_template["created"]:
            templates_created += 1
            tasks_created += weekend_template["tasks_created"]
        else:
            tasks_created += weekend_template["tasks_created"]

        weekday_doc = weekday_template["template"]
        weekend_doc = weekend_template["template"]

        existing_days = await self._timetable_repo.find_schedule_days_by_user(user_id)
        day_map = {day.day_of_week: day for day in existing_days}

        for day_name in DAY_ORDER:
            expected_template = (
                weekday_doc if day_name in WEEKDAY_DAYS else weekend_doc
            )
            day_doc = day_map.get(day_name)
            if day_doc is None:
                await self._timetable_repo.create_schedule_day(
                    TimetableScheduleDayInDB(
                        user_id=user_id,
                        day_of_week=day_name,
                        template_id=str(expected_template.id),
                        default_template_id=str(expected_template.id),
                        is_custom=False,
                        custom_schedule_id=None,
                    )
                )
                days_created += 1
                continue

            needs_update = False
            update_data: dict[str, object] = {}

            if day_doc.default_template_id != str(expected_template.id):
                update_data["default_template_id"] = str(expected_template.id)
                needs_update = True

            if not day_doc.is_custom:
                if day_doc.template_id != str(expected_template.id):
                    update_data["template_id"] = str(expected_template.id)
                    needs_update = True
                if day_doc.custom_schedule_id is not None:
                    update_data["custom_schedule_id"] = None
                    needs_update = True
            else:
                custom_schedule = await self._timetable_repo.find_custom_schedule_by_id_and_user(
                    user_id, day_doc.custom_schedule_id or ""
                )
                if custom_schedule is None:
                    update_data["template_id"] = str(expected_template.id)
                    update_data["is_custom"] = False
                    update_data["custom_schedule_id"] = None
                    needs_update = True

            if needs_update:
                update_data["updated_at"] = datetime.now(timezone.utc)
                await self._timetable_repo.update_schedule_day(
                    str(day_doc.id), update_data
                )

        return {
            "templates_created": templates_created,
            "days_created": days_created,
            "tasks_created": tasks_created,
        }

    async def _ensure_default_template(
        self,
        user_id: str,
        template_name: str,
        template_type: str,
        seed_tasks: list[dict],
    ) -> dict[str, object]:
        """Create a default template and seed tasks if missing."""
        template = await self._timetable_repo.find_template_by_type_and_user(
            user_id, template_type
        )
        created = False
        tasks_created = 0

        if template is None:
            template = TimetableTemplateInDB(
                user_id=user_id,
                name=template_name,
                template_type=template_type,
                is_default=True,
            )
            template = await self._timetable_repo.create_template(template)
            created = True

        existing_tasks = await self._timetable_repo.find_tasks_by_template_id(
            user_id, str(template.id)
        )
        if not existing_tasks:
            for index, task_data in enumerate(seed_tasks):
                task = TimetableTaskInDB(
                    user_id=user_id,
                    template_id=str(template.id),
                    custom_schedule_id=None,
                    title=task_data["title"],
                    emoji=task_data["emoji"],
                    category_id=None,
                    description="",
                    start_time=task_data["start_time"],
                    end_time=task_data["end_time"],
                    duration_minutes=_calculate_duration_minutes(
                        task_data["start_time"], task_data["end_time"]
                    ),
                    priority=task_data["priority"],
                    color=task_data["color"],
                    sort_order=task_data["sort_order"],
                    is_active=True,
                )
                self._ensure_no_overlap(task, existing_tasks)
                await self._timetable_repo.create_task(task)
                existing_tasks.append(task)
                tasks_created += 1

        return {
            "template": template,
            "created": created,
            "tasks_created": tasks_created,
        }

    async def _resolve_template_for_day(
        self,
        user_id: str,
        schedule_day: TimetableScheduleDayInDB,
    ) -> TimetableTemplateInDB:
        """Resolve the active template for a schedule day."""
        template = await self._timetable_repo.find_template_by_id_and_user(
            user_id, schedule_day.template_id
        )
        if template is not None:
            return template
        return await self._fallback_template_for_day(user_id, schedule_day.day_of_week)

    async def _fallback_template_for_day(
        self, user_id: str, day_of_week: str
    ) -> TimetableTemplateInDB:
        """Get the default template for a weekday group."""
        normalized_day = _normalize_day_of_week(day_of_week)
        template_type = (
            WEEKDAY_TEMPLATE_TYPE
            if normalized_day in WEEKDAY_DAYS
            else WEEKEND_TEMPLATE_TYPE
        )
        template = await self._timetable_repo.find_template_by_type_and_user(
            user_id, template_type
        )
        if template is not None:
            return template

        result = await self._ensure_default_template(
            user_id,
            WEEKDAY_TEMPLATE_NAME if template_type == WEEKDAY_TEMPLATE_TYPE else WEEKEND_TEMPLATE_NAME,
            template_type,
            WEEKDAY_TEMPLATE_TASKS
            if template_type == WEEKDAY_TEMPLATE_TYPE
            else WEEKEND_TEMPLATE_TASKS,
        )
        return result["template"]  # type: ignore[return-value]

    async def _get_schedule_day_or_raise(
        self, user_id: str, day_of_week: str
    ) -> TimetableScheduleDayInDB:
        """Get a schedule day or raise a not-found error."""
        normalized_day = _normalize_day_of_week(day_of_week)
        schedule_day = await self._timetable_repo.find_schedule_day_by_day_and_user(
            user_id, normalized_day
        )
        if schedule_day is None:
            raise TimetableDayNotFoundError(err.ERR_TIMETABLE_DAY_NOT_FOUND)
        return schedule_day

    def _validate_task_scope(
        self, payload: TimetableTaskCreateRequest
    ) -> tuple[str | None, str | None]:
        """Validate the task scope and ensure exactly one target is set."""
        has_template = payload.template_id is not None
        has_custom_schedule = payload.custom_schedule_id is not None
        if has_template == has_custom_schedule:
            raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)
        return payload.template_id, payload.custom_schedule_id

    def _resolve_updated_scope(
        self,
        task: TimetableTaskInDB,
        update_data: dict,
    ) -> tuple[str | None, str | None]:
        """Resolve the target scope for a task update."""
        template_id = update_data.get("template_id", task.template_id)
        custom_schedule_id = update_data.get(
            "custom_schedule_id", task.custom_schedule_id
        )
        if bool(template_id) == bool(custom_schedule_id):
            raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)
        return template_id, custom_schedule_id

    def _resolve_duration(self, start_time: str, end_time: str) -> int:
        """Validate times and calculate duration."""
        return _calculate_duration_minutes(start_time, end_time)

    def _ensure_no_overlap(
        self,
        candidate: TimetableTaskInDB,
        existing_tasks: list[TimetableTaskInDB],
        exclude_task_id: str | None = None,
    ) -> None:
        """Ensure the candidate task does not overlap with existing tasks."""
        candidate_intervals = _task_intervals(candidate)
        for task in existing_tasks:
            if exclude_task_id is not None and str(task.id) == exclude_task_id:
                continue
            task_intervals = _task_intervals(task)
            for candidate_interval in candidate_intervals:
                for task_interval in task_intervals:
                    if _intervals_overlap(candidate_interval, task_interval):
                        raise TimetableValidationError(err.ERR_TIMETABLE_INVALID)

    def _find_current_task(
        self, tasks: list[TimetableTaskResponse], current_minutes: int
    ) -> TimetableTaskResponse | None:
        """Find the task currently in progress."""
        for task in tasks:
            start_minutes = _time_to_minutes(task.start_time)
            end_minutes = _time_to_minutes(task.end_time)
            if end_minutes <= start_minutes:
                end_minutes += 24 * 60
            if start_minutes <= current_minutes < end_minutes:
                return task
            if start_minutes <= current_minutes + 24 * 60 < end_minutes:
                return task
        return None

    def _find_next_task(
        self, tasks: list[TimetableTaskResponse], current_minutes: int
    ) -> TimetableTaskResponse | None:
        """Find the next upcoming task."""
        next_candidate: tuple[int, TimetableTaskResponse] | None = None
        for task in tasks:
            start_minutes = _time_to_minutes(task.start_time)
            candidate_start = (
                start_minutes
                if start_minutes > current_minutes
                else start_minutes + 24 * 60
            )
            if next_candidate is None or candidate_start < next_candidate[0]:
                next_candidate = (candidate_start, task)
        return None if next_candidate is None else next_candidate[1]
