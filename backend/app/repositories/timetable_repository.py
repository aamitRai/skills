"""Timetable repository — Beanie async data access."""

import logging
import re
from datetime import datetime, timezone

from app.models.timetable import (
    CustomSchedule,
    TimetableScheduleDay,
    TimetableTask,
    TimetableTemplate,
)

logger = logging.getLogger(__name__)


class TimetableRepository:
    """Data access layer for timetable documents."""

    async def find_templates_by_user(self, user_id: str) -> list[TimetableTemplate]:
        """Find all timetable templates owned by a user."""
        return await TimetableTemplate.find(
            TimetableTemplate.user_id == user_id
        ).to_list()

    async def find_template_by_id(
        self, template_id: str
    ) -> TimetableTemplate | None:
        """Find a timetable template by ID."""
        return await TimetableTemplate.get(template_id)

    async def find_template_by_id_and_user(
        self, user_id: str, template_id: str
    ) -> TimetableTemplate | None:
        """Find a timetable template by ID and owner."""
        template = await TimetableTemplate.get(template_id)
        if template is None or template.user_id != user_id:
            return None
        return template

    async def find_template_by_name_and_user(
        self, user_id: str, name: str
    ) -> TimetableTemplate | None:
        """Find a timetable template by name for a user."""
        return await TimetableTemplate.find_one(
            {
                "user_id": user_id,
                "name": {"$regex": f"^{re.escape(name)}$", "$options": "i"},
            }
        )

    async def find_template_by_type_and_user(
        self, user_id: str, template_type: str
    ) -> TimetableTemplate | None:
        """Find a default template by type for a user."""
        return await TimetableTemplate.find_one(
            {
                "user_id": user_id,
                "template_type": template_type,
                "is_default": True,
            }
        )

    async def create_template(
        self, template: TimetableTemplate
    ) -> TimetableTemplate:
        """Create a timetable template."""
        await template.create()
        logger.info("Timetable template created", extra={"template_id": str(template.id)})
        return template

    async def update_template(
        self, template_id: str, update_data: dict
    ) -> TimetableTemplate | None:
        """Update a timetable template."""
        template = await self.find_template_by_id(template_id)
        if template is None:
            return None
        update_data.setdefault("updated_at", datetime.now(timezone.utc))
        for key, value in update_data.items():
            setattr(template, key, value)
        await template.save()
        return template

    async def delete_template(self, template_id: str) -> bool:
        """Delete a timetable template."""
        template = await self.find_template_by_id(template_id)
        if template is None:
            return False
        await template.delete()
        logger.info("Timetable template deleted", extra={"template_id": template_id})
        return True

    async def find_tasks_by_template_id(
        self, user_id: str, template_id: str
    ) -> list[TimetableTask]:
        """Find all tasks that belong to a template."""
        return await TimetableTask.find(
            {
                "user_id": user_id,
                "template_id": template_id,
            }
        ).to_list()

    async def find_tasks_by_custom_schedule_id(
        self, user_id: str, custom_schedule_id: str
    ) -> list[TimetableTask]:
        """Find all tasks that belong to a custom schedule."""
        return await TimetableTask.find(
            {
                "user_id": user_id,
                "custom_schedule_id": custom_schedule_id,
            }
        ).to_list()

    async def find_task_by_id(self, task_id: str) -> TimetableTask | None:
        """Find a timetable task by ID."""
        return await TimetableTask.get(task_id)

    async def find_task_by_id_and_user(
        self, user_id: str, task_id: str
    ) -> TimetableTask | None:
        """Find a timetable task by ID and owner."""
        task = await TimetableTask.get(task_id)
        if task is None or task.user_id != user_id:
            return None
        return task

    async def create_task(self, task: TimetableTask) -> TimetableTask:
        """Create a timetable task."""
        await task.create()
        logger.info("Timetable task created", extra={"task_id": str(task.id)})
        return task

    async def update_task(
        self, task_id: str, update_data: dict
    ) -> TimetableTask | None:
        """Update a timetable task."""
        task = await self.find_task_by_id(task_id)
        if task is None:
            return None
        update_data.setdefault("updated_at", datetime.now(timezone.utc))
        for key, value in update_data.items():
            setattr(task, key, value)
        await task.save()
        return task

    async def delete_task(self, task_id: str) -> bool:
        """Delete a timetable task."""
        task = await self.find_task_by_id(task_id)
        if task is None:
            return False
        await task.delete()
        logger.info("Timetable task deleted", extra={"task_id": task_id})
        return True

    async def find_schedule_days_by_user(
        self, user_id: str
    ) -> list[TimetableScheduleDay]:
        """Find all schedule days for a user."""
        return await TimetableScheduleDay.find(
            TimetableScheduleDay.user_id == user_id
        ).to_list()

    async def find_schedule_day_by_day_and_user(
        self, user_id: str, day_of_week: str
    ) -> TimetableScheduleDay | None:
        """Find a schedule day for a given weekday."""
        return await TimetableScheduleDay.find_one(
            {
                "user_id": user_id,
                "day_of_week": day_of_week,
            }
        )

    async def create_schedule_day(
        self, schedule_day: TimetableScheduleDay
    ) -> TimetableScheduleDay:
        """Create a schedule day mapping."""
        await schedule_day.create()
        return schedule_day

    async def update_schedule_day(
        self, schedule_day_id: str, update_data: dict
    ) -> TimetableScheduleDay | None:
        """Update a schedule day mapping."""
        schedule_day = await TimetableScheduleDay.get(schedule_day_id)
        if schedule_day is None:
            return None
        update_data.setdefault("updated_at", datetime.now(timezone.utc))
        for key, value in update_data.items():
            setattr(schedule_day, key, value)
        await schedule_day.save()
        return schedule_day

    async def find_custom_schedule_by_id(
        self, custom_schedule_id: str
    ) -> CustomSchedule | None:
        """Find a custom schedule by ID."""
        return await CustomSchedule.get(custom_schedule_id)

    async def find_custom_schedule_by_id_and_user(
        self, user_id: str, custom_schedule_id: str
    ) -> CustomSchedule | None:
        """Find a custom schedule by ID and owner."""
        custom_schedule = await CustomSchedule.get(custom_schedule_id)
        if custom_schedule is None or custom_schedule.user_id != user_id:
            return None
        return custom_schedule

    async def create_custom_schedule(
        self, custom_schedule: CustomSchedule
    ) -> CustomSchedule:
        """Create a custom schedule."""
        await custom_schedule.create()
        return custom_schedule

    async def delete_custom_schedule(self, custom_schedule_id: str) -> bool:
        """Delete a custom schedule."""
        custom_schedule = await self.find_custom_schedule_by_id(custom_schedule_id)
        if custom_schedule is None:
            return False
        await custom_schedule.delete()
        return True

    async def delete_tasks_by_template(self, user_id: str, template_id: str) -> int:
        """Delete all tasks associated with a template."""
        tasks = await self.find_tasks_by_template_id(user_id, template_id)
        deleted = 0
        for task in tasks:
            await task.delete()
            deleted += 1
        return deleted

    async def delete_tasks_by_custom_schedule(
        self, user_id: str, custom_schedule_id: str
    ) -> int:
        """Delete all tasks associated with a custom schedule."""
        tasks = await self.find_tasks_by_custom_schedule_id(user_id, custom_schedule_id)
        deleted = 0
        for task in tasks:
            await task.delete()
            deleted += 1
        return deleted
