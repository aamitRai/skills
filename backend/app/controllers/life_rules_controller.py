"""Life rule controller - HTTP-level handling for life rule endpoints."""

from fastapi import status
from fastapi.responses import Response

from app.schemas.life_rules_schemas import (
    LifeRuleCreateRequest,
    LifeRuleResponse,
    LifeRuleUpdateRequest,
)
from app.services.life_rules_service import LifeRuleService


class LifeRuleController:
    """Controller for life rule endpoints."""

    def __init__(self, service: LifeRuleService) -> None:
        self._service = service

    async def list_all(self, user_id: str) -> list[LifeRuleResponse]:
        return await self._service.get_all(user_id)

    async def get_by_id(self, user_id: str, rule_id: str) -> LifeRuleResponse:
        return await self._service.get_by_id(user_id, rule_id)

    async def create(
        self, user_id: str, payload: LifeRuleCreateRequest
    ) -> LifeRuleResponse:
        return await self._service.create(user_id, payload)

    async def update(
        self, user_id: str, rule_id: str, payload: LifeRuleUpdateRequest
    ) -> LifeRuleResponse:
        return await self._service.update(user_id, rule_id, payload)

    async def delete(self, user_id: str, rule_id: str) -> Response:
        await self._service.delete(user_id, rule_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

