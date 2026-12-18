"""Life rule repository - Beanie async data access."""

import logging

from app.models.life_rules import LifeRule

logger = logging.getLogger(__name__)


class LifeRuleRepository:
    """Data access layer for life rule documents."""

    async def find_all_by_user(self, user_id: str) -> list[LifeRule]:
        return await LifeRule.find(LifeRule.user_id == user_id).to_list()

    async def find_by_id(self, rule_id: str) -> LifeRule | None:
        return await LifeRule.get(rule_id)

    async def find_by_id_and_user(
        self, user_id: str, rule_id: str
    ) -> LifeRule | None:
        rule = await LifeRule.get(rule_id)
        if rule is None or rule.user_id != user_id:
            return None
        return rule

    async def create(self, rule: LifeRule) -> LifeRule:
        await rule.create()
        logger.info("Life rule created", extra={"rule_id": str(rule.id)})
        return rule

    async def update(self, rule_id: str, update_data: dict) -> LifeRule | None:
        rule = await self.find_by_id(rule_id)
        if rule is None:
            return None
        for key, value in update_data.items():
            setattr(rule, key, value)
        await rule.save()
        return rule

    async def delete(self, rule_id: str) -> bool:
        rule = await self.find_by_id(rule_id)
        if rule is None:
            return False
        await rule.delete()
        logger.info("Life rule deleted", extra={"rule_id": rule_id})
        return True

    async def next_sort_order(self, user_id: str) -> int:
        rules = await self.find_all_by_user(user_id)
        if not rules:
            return 0
        return max(rule.sort_order for rule in rules) + 1

