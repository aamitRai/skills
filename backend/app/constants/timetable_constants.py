"""Timetable module constants."""

DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

WEEKDAY_DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
]

WEEKEND_DAYS = [
    "Saturday",
    "Sunday",
]

WEEKDAY_TEMPLATE_NAME = "Weekday Template"
WEEKEND_TEMPLATE_NAME = "Weekend Template"

WEEKDAY_TEMPLATE_TYPE = "weekday"
WEEKEND_TEMPLATE_TYPE = "weekend"
CUSTOM_TEMPLATE_TYPE = "custom"

DEFAULT_TEMPLATE_TYPES = {
    WEEKDAY_TEMPLATE_TYPE,
    WEEKEND_TEMPLATE_TYPE,
}

WEEKDAY_TEMPLATE_TASKS = [
    {
        "title": "Gym",
        "emoji": "🏋",
        "start_time": "08:00",
        "end_time": "09:00",
        "priority": "high",
        "color": "#4FD1C5",
        "sort_order": 0,
    },
    {
        "title": "Breakfast",
        "emoji": "🍽",
        "start_time": "09:00",
        "end_time": "10:00",
        "priority": "medium",
        "color": "#7DD3FC",
        "sort_order": 1,
    },
    {
        "title": "Office",
        "emoji": "💻",
        "start_time": "10:00",
        "end_time": "20:00",
        "priority": "high",
        "color": "#A78BFA",
        "sort_order": 2,
    },
    {
        "title": "Dinner",
        "emoji": "🍽",
        "start_time": "20:00",
        "end_time": "22:00",
        "priority": "medium",
        "color": "#F59E0B",
        "sort_order": 3,
    },
    {
        "title": "English",
        "emoji": "📖",
        "start_time": "22:00",
        "end_time": "23:00",
        "priority": "medium",
        "color": "#10B981",
        "sort_order": 4,
    },
    {
        "title": "DSA",
        "emoji": "🧠",
        "start_time": "23:00",
        "end_time": "01:00",
        "priority": "high",
        "color": "#EF4444",
        "sort_order": 5,
    },
    {
        "title": "Talk",
        "emoji": "📞",
        "start_time": "01:00",
        "end_time": "01:30",
        "priority": "low",
        "color": "#22C55E",
        "sort_order": 6,
    },
    {
        "title": "Sleep",
        "emoji": "😴",
        "start_time": "01:30",
        "end_time": "08:00",
        "priority": "high",
        "color": "#6366F1",
        "sort_order": 7,
    },
]

WEEKEND_TEMPLATE_TASKS = [
    {
        "title": "Gym",
        "emoji": "🏋",
        "start_time": "08:00",
        "end_time": "09:00",
        "priority": "high",
        "color": "#4FD1C5",
        "sort_order": 0,
    },
    {
        "title": "Personal Projects",
        "emoji": "🛠",
        "start_time": "10:00",
        "end_time": "12:00",
        "priority": "medium",
        "color": "#A78BFA",
        "sort_order": 1,
    },
    {
        "title": "German",
        "emoji": "📚",
        "start_time": "12:00",
        "end_time": "15:00",
        "priority": "medium",
        "color": "#10B981",
        "sort_order": 2,
    },
    {
        "title": "Family",
        "emoji": "👨‍👩‍👧‍👦",
        "start_time": "15:00",
        "end_time": "18:00",
        "priority": "high",
        "color": "#F59E0B",
        "sort_order": 3,
    },
    {
        "title": "Interview Practice",
        "emoji": "💼",
        "start_time": "18:00",
        "end_time": "20:00",
        "priority": "high",
        "color": "#EF4444",
        "sort_order": 4,
    },
]
