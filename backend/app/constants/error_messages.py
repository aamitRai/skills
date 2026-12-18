"""HTTP error messages returned to clients via HTTPException.detail."""

# ─── Auth ────────────────────────────────────────────────────────────────────

ERR_INVALID_CREDENTIALS = "Invalid email or password"
ERR_NOT_AUTHENTICATED = "Missing or invalid authorization header"
ERR_TOKEN_INVALID = "Invalid or expired token"
ERR_TOKEN_DECODE_FAILED = "Failed to decode token"
ERR_USER_NOT_FOUND = "User not found"
ERR_EMAIL_REGISTERED = "Email already registered"

# ─── Categories ──────────────────────────────────────────────────────────────

ERR_CATEGORY_NOT_FOUND = "Category not found"
ERR_CATEGORY_DUPLICATE = "A category with this name already exists"

# ─── Skills ──────────────────────────────────────────────────────────────────

ERR_SKILL_NOT_FOUND = "Skill not found"
ERR_SKILL_DUPLICATE = "A skill with this name already exists in this category"

# ─── Comments ────────────────────────────────────────────────────────────────

ERR_COMMENT_NOT_FOUND = "Comment not found"

# ─── Timetable ───────────────────────────────────────────────────────────────

ERR_TIMETABLE_TEMPLATE_DUPLICATE = "A timetable template with this name already exists"
ERR_TIMETABLE_TEMPLATE_NOT_FOUND = "Timetable template not found"
ERR_TIMETABLE_TASK_NOT_FOUND = "Timetable task not found"
ERR_TIMETABLE_DAY_NOT_FOUND = "Timetable day not found"
ERR_TIMETABLE_SCHEDULE_NOT_FOUND = "Timetable schedule not found"
ERR_TIMETABLE_INVALID = "Invalid timetable configuration"

# ─── Goals ──────────────────────────────────────────────────────────────────

ERR_GOAL_NOT_FOUND = "Goal card not found"
ERR_GOAL_INVALID = "Invalid goal card configuration"
ERR_GOAL_ITEMS_REQUIRED = "At least one goal item is required"

# ─── Life Rules ─────────────────────────────────────────────────────────────

ERR_LIFE_RULE_NOT_FOUND = "Life rule not found"
ERR_LIFE_RULE_INVALID = "Invalid life rule configuration"

# ─── Lessons Learned ────────────────────────────────────────────────────────

ERR_LESSON_NOT_FOUND = "Lesson learned not found"
ERR_LESSON_INVALID = "Invalid lesson learned configuration"

# ─── General ─────────────────────────────────────────────────────────────────

ERR_INTERNAL = "An unexpected error occurred"
