"""Goal card repository - Beanie async data access."""

import logging

from app.models.goals import GoalCard

logger = logging.getLogger(__name__)


class GoalCardRepository:
    """Data access layer for goal card documents."""

    async def find_all_by_user(self, user_id: str) -> list[GoalCard]:
        """Find all goal cards owned by a user."""
        return await GoalCard.find(GoalCard.user_id == user_id).to_list()

    async def find_by_id(self, goal_id: str) -> GoalCard | None:
        """Find a goal card by ID."""
        return await GoalCard.get(goal_id)

    async def find_by_id_and_user(
        self, user_id: str, goal_id: str
    ) -> GoalCard | None:
        """Find a goal card by ID and owner."""
        goal = await GoalCard.get(goal_id)
        if goal is None or goal.user_id != user_id:
            return None
        return goal

    async def create(self, goal: GoalCard) -> GoalCard:
        """Insert a new goal card document."""
        await goal.create()
        logger.info("Goal card created", extra={"goal_id": str(goal.id)})
        return goal

    async def update(self, goal_id: str, update_data: dict) -> GoalCard | None:
        """Update a goal card document."""
        goal = await self.find_by_id(goal_id)
        if goal is None:
            return None
        for key, value in update_data.items():
            setattr(goal, key, value)
        await goal.save()
        return goal

    async def delete(self, goal_id: str) -> bool:
        """Remove a goal card document."""
        goal = await self.find_by_id(goal_id)
        if goal is None:
            return False
        await goal.delete()
        logger.info("Goal card deleted", extra={"goal_id": goal_id})
        return True

    async def next_sort_order(self, user_id: str) -> int:
        """Return the next sort order for a user's goal cards."""
        goals = await self.find_all_by_user(user_id)
        if not goals:
            return 0
        return max(goal.sort_order for goal in goals) + 1

    async def count_by_user(self, user_id: str) -> int:
        """Count goal cards owned by a user."""
        return await GoalCard.find(GoalCard.user_id == user_id).count()
