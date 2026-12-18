"""Goal card API routes."""

from fastapi import APIRouter, Depends, status

from app.controllers.goals_controller import GoalCardController
from app.dependencies import get_goal_card_controller
from app.middleware.auth_middleware import get_current_user_id
from app.schemas.goals_schemas import (
    GoalCardCreateRequest,
    GoalCardResponse,
    GoalCardUpdateRequest,
)

router = APIRouter(prefix="/api/goals", tags=["goals"])


@router.get("/", response_model=list[GoalCardResponse], status_code=status.HTTP_200_OK)
async def list_goals(
    user_id: str = Depends(get_current_user_id),
    controller: GoalCardController = Depends(get_goal_card_controller),
) -> list[GoalCardResponse]:
    """List goal cards for the current user."""
    return await controller.list_all(user_id)


@router.get(
    "/{goal_id}",
    response_model=GoalCardResponse,
    status_code=status.HTTP_200_OK,
)
async def get_goal(
    goal_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: GoalCardController = Depends(get_goal_card_controller),
) -> GoalCardResponse:
    """Get a goal card by ID."""
    return await controller.get_by_id(user_id, goal_id)


@router.post(
    "/",
    response_model=GoalCardResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_goal(
    payload: GoalCardCreateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: GoalCardController = Depends(get_goal_card_controller),
) -> GoalCardResponse:
    """Create a new goal card."""
    return await controller.create(user_id, payload)


@router.patch(
    "/{goal_id}",
    response_model=GoalCardResponse,
    status_code=status.HTTP_200_OK,
)
async def update_goal(
    goal_id: str,
    payload: GoalCardUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: GoalCardController = Depends(get_goal_card_controller),
) -> GoalCardResponse:
    """Update a goal card."""
    return await controller.update(user_id, goal_id, payload)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    goal_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: GoalCardController = Depends(get_goal_card_controller),
) -> None:
    """Delete a goal card."""
    await controller.delete(user_id, goal_id)
