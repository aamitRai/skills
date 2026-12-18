"""Beanie document models package."""

from app.models.user import User
from app.models.category import Category, Skill
from app.models.life_rules import LifeRule
from app.models.lessons_learned import LessonLearned
from app.models.progress import SkillProgress
from app.models.comment import Comment
from app.models.goals import GoalCard
from app.models.quote import Quote
from app.models.settings import UserSettings
from app.models.timetable import (
    CustomSchedule,
    TimetableScheduleDay,
    TimetableTask,
    TimetableTemplate,
)

__all__ = [
    "User",
    "Category",
    "Skill",
    "LifeRule",
    "LessonLearned",
    "SkillProgress",
    "Comment",
    "GoalCard",
    "Quote",
    "UserSettings",
    "TimetableTemplate",
    "TimetableTask",
    "TimetableScheduleDay",
    "CustomSchedule",
]
