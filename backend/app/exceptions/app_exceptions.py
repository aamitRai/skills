"""Application-wide exception classes."""


class AppError(Exception):
    """Base application exception."""


class InvalidCredentialsError(AppError):
    """Invalid login credentials."""


class UserNotFoundError(AppError):
    """User not found."""


class TokenError(AppError):
    """Token creation or validation failed."""


class CategoryNotFoundError(AppError):
    """Category not found."""


class SkillNotFoundError(AppError):
    """Skill not found."""


class CommentNotFoundError(AppError):
    """Comment not found."""


class DuplicateError(AppError):
    """A resource with the same name already exists."""


class TimetableTemplateNotFoundError(AppError):
    """Timetable template not found."""


class TimetableTaskNotFoundError(AppError):
    """Timetable task not found."""


class TimetableDayNotFoundError(AppError):
    """Timetable day not found."""


class TimetableScheduleNotFoundError(AppError):
    """Timetable schedule not found."""


class TimetableValidationError(AppError):
    """Timetable validation failed."""


class GoalCardNotFoundError(AppError):
    """Goal card not found."""


class GoalCardValidationError(AppError):
    """Goal card validation failed."""


class LifeRuleNotFoundError(AppError):
    """Life rule not found."""


class LifeRuleValidationError(AppError):
    """Life rule validation failed."""


class LessonLearnedNotFoundError(AppError):
    """Lesson learned not found."""


class LessonLearnedValidationError(AppError):
    """Lesson learned validation failed."""
