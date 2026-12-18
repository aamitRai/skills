"""Life rule API routes."""

from fastapi import APIRouter, Depends, status

from app.controllers.life_rules_controller import LifeRuleController
from app.dependencies import get_life_rule_controller
from app.middleware.auth_middleware import get_current_user_id
from app.schemas.life_rules_schemas import (
    LifeRuleCreateRequest,
    LifeRuleResponse,
    LifeRuleUpdateRequest,
)

router = APIRouter(prefix="/api/life-rules", tags=["life-rules"])


@router.get("/", response_model=list[LifeRuleResponse], status_code=status.HTTP_200_OK)
async def list_life_rules(
    user_id: str = Depends(get_current_user_id),
    controller: LifeRuleController = Depends(get_life_rule_controller),
) -> list[LifeRuleResponse]:
    return await controller.list_all(user_id)


@router.get(
    "/{rule_id}",
    response_model=LifeRuleResponse,
    status_code=status.HTTP_200_OK,
)
async def get_life_rule(
    rule_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: LifeRuleController = Depends(get_life_rule_controller),
) -> LifeRuleResponse:
    return await controller.get_by_id(user_id, rule_id)


@router.post(
    "/",
    response_model=LifeRuleResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_life_rule(
    payload: LifeRuleCreateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: LifeRuleController = Depends(get_life_rule_controller),
) -> LifeRuleResponse:
    return await controller.create(user_id, payload)


@router.patch(
    "/{rule_id}",
    response_model=LifeRuleResponse,
    status_code=status.HTTP_200_OK,
)
async def update_life_rule(
    rule_id: str,
    payload: LifeRuleUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    controller: LifeRuleController = Depends(get_life_rule_controller),
) -> LifeRuleResponse:
    return await controller.update(user_id, rule_id, payload)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_life_rule(
    rule_id: str,
    user_id: str = Depends(get_current_user_id),
    controller: LifeRuleController = Depends(get_life_rule_controller),
) -> None:
    await controller.delete(user_id, rule_id)

