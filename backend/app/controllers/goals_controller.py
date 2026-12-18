"""Goal card controller - HTTP-level handling for goal endpoints."""

from fastapi import status
from fastapi.responses import Response

from app.schemas.goals_schemas import (
    GoalCardCreateRequest,
    GoalCardResponse,
    GoalCardUpdateRequest,
)
from app.services.goals_service import GoalCardService


class GoalCardController:
    """Controller for goal endpoints."""

    def __init__(self, service: GoalCardService) -> None:
        self._service = service

    async def list_all(self, user_id: str) -> list[GoalCardResponse]:
        """GET /goals - list goal cards."""
        return await self._service.get_all(user_id)

    async def get_by_id(self, user_id: str, goal_id: str) -> GoalCardResponse:
        """GET /goals/{goal_id} - get a goal card."""
        return await self._service.get_by_id(user_id, goal_id)

    async def create(
        self, user_id: str, payload: GoalCardCreateRequest
    ) -> GoalCardResponse:
        """POST /goals - create a goal card."""
        return await self._service.create(user_id, payload)

    async def update(
        self, user_id: str, goal_id: str, payload: GoalCardUpdateRequest
    ) -> GoalCardResponse:
        """PATCH /goals/{goal_id} - update a goal card."""
        return await self._service.update(user_id, goal_id, payload)

    async def delete(self, user_id: str, goal_id: str) -> Response:
        """DELETE /goals/{goal_id} - delete a goal card."""
        await self._service.delete(user_id, goal_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
