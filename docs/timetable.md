# Career OS - Time Table Module Requirement Document

**Module Name:** Time Table (Weekly Planner)

**Version:** 1.0

**Status:** Planning

---

# 1. Overview

The Time Table module is designed to help users organize their weekly routine instead of creating date-based schedules.

Unlike Google Calendar, this module focuses on **recurring weekly routines**, allowing users to know exactly **what they should be doing right now**.

The module should provide a beautiful, modern UI with a scalable backend architecture capable of handling template inheritance, custom schedules, reminders, analytics, and future AI recommendations.

---

# 2. Objectives

## Primary Goals

- Build a beautiful and interactive timetable.
- Support recurring weekly schedules.
- Avoid date-based scheduling.
- Allow quick editing of recurring routines.
- Provide a "Current Task" dashboard.
- Support drag-and-drop editing.
- Keep the backend scalable and maintainable.

---

# 3. Core Philosophy

The schedule is based on **weekly recurrence**, not dates.

Instead of creating schedules every Monday, users create reusable templates.

For example:

- Monday → Weekday Template
- Tuesday → Weekday Template
- Wednesday → Weekday Template
- Thursday → Weekday Template
- Friday → Weekday Template
- Saturday → Weekend Template
- Sunday → Weekend Template

This eliminates duplicate data and simplifies maintenance.

---

# 4. Functional Requirements

## 4.1 Dashboard

The dashboard should immediately answer:

- What am I doing now?
- What is my next task?
- How much time remains?
- What is today's schedule?

### Dashboard Components

- Current Task Card
- Progress Ring
- Current Time Indicator
- Upcoming Tasks
- Daily Timeline
- Daily Statistics

---

## 4.2 Weekly Schedule

The module should provide:

```
Monday
Tuesday
Wednesday
Thursday
Friday
Saturday
Sunday
```

Each day should indicate whether it uses:

- Linked Template
- Custom Schedule

Example

```
Monday
🔗 Weekday Template

Wednesday
⭐ Custom Schedule
```

---

# 5. Schedule Templates

The application should include reusable templates.

Default templates

- Weekday Template
- Weekend Template

A template contains multiple recurring tasks.

Example

Weekday

```
08:00 - Gym
09:00 - Breakfast
10:00 - Office
20:00 - Dinner
22:00 - English
23:00 - DSA
01:00 - Talk
01:30 - Sleep
```

Weekend

```
08:00 - Gym
10:00 - Personal Projects
12:00 - German
15:00 - Family
18:00 - Interview Practice
```

---

# 6. Editing Flow

## Edit Template

When editing a template,

Every linked day should automatically update.

Example

Before

```
Gym
08:00
```

After

```
Gym
09:00
```

Result

```
Monday
Tuesday
Wednesday
Thursday
Friday

All updated automatically.
```

---

## Custom Day

Suppose Wednesday has a different routine.

User clicks

```
Detach From Template
```

System creates an independent schedule.

Now

```
Monday
Linked

Tuesday
Linked

Wednesday
Custom

Thursday
Linked

Friday
Linked
```

Future template changes will not affect Wednesday.

---

## Reattach

The user should be able to reconnect a custom day back to the template.

Example

```
Reattach Wednesday

↓

Delete custom schedule

↓

Use Weekday Template
```

---

# 7. Timeline Editor

The editor should be visually appealing.

Features

- Vertical Timeline
- Drag & Drop
- Resize Tasks
- Duplicate Tasks
- Delete Tasks
- Color Labels
- Emoji Support
- Current Time Indicator

Example

```
08:00

🏋 Gym

----------------

09:00

🍽 Breakfast

----------------

10:00

💻 Office

----------------

20:00

🍽 Dinner

----------------

22:00

📖 English

----------------

23:00

🧠 DSA

----------------

01:00

📞 Talk

----------------

01:30

😴 Sleep
```

---

# 8. Task Management

Each task should contain

- Title
- Emoji
- Category
- Description
- Start Time
- End Time
- Duration
- Priority
- Color
- Reminder
- Status
- Notes

---

# 9. UI Requirements

The design should follow a modern productivity application.

### Design Style

- Dark Theme
- Glassmorphism (optional)
- Smooth animations
- Rounded Cards
- Minimal Design
- High contrast
- Responsive Layout

---

## Main Components

### Current Task Card

Shows

- Current Activity
- Remaining Time
- Progress Bar
- Next Task

---

### Timeline

24-hour timeline with

- Current time indicator
- Scroll support
- Animated transitions

---

### Progress Ring

Shows

Daily completion percentage.

---

### Statistics

Examples

```
Study

3 hrs

Office

10 hrs

Sleep

6.5 hrs

Fitness

1 hr
```

---

### Floating Action Button

```
+

Add Task
```

---

# 10. Database Design

## schedule_templates

Purpose

Stores reusable schedule templates.

Fields

```
id

name

type

created_by

created_at

updated_at
```

Example

```
Weekday

Weekend
```

---

## template_tasks

Purpose

Stores tasks belonging to templates.

Fields

```
id

template_id

title

emoji

category_id

description

start_time

end_time

duration

priority

color

sort_order

is_active

created_at

updated_at
```

---

## schedule_days

Purpose

Maps each weekday to a template.

Fields

```
id

day_of_week

template_id

is_custom

custom_schedule_id
```

Example

```
Monday

Weekday

false
```

---

## custom_tasks

Purpose

Stores tasks for customized days.

Fields

```
id

day_of_week

title

emoji

category_id

description

start_time

end_time

priority

color

sort_order

created_at

updated_at
```

---

# 11. Implementation Phases

## Phase 1: Backend Implementation

Build the scheduling engine, database layer, and API contract first.

### Backend Architecture

```
React + Vite

↓

REST API

↓

FastAPI

↓

Controller / Service Layer

↓

Beanie / Motor Data Layer

↓

MongoDB
```

### Backend Scope

- Define timetable data models for templates, tasks, days, and custom schedules.
- Implement repository and service layers for schedule operations.
- Build CRUD APIs for templates, tasks, linked days, and custom days.
- Add validation for overlapping tasks, overnight tasks, and schedule ordering.
- Implement seed/bootstrap flows for default templates such as Weekday and Weekend.
- Add authentication, user ownership, and any backend settings needed for persistence.
- Cover the backend with tests for core schedule rules and API behavior.

### Backend Deliverables

- Database schema and model definitions
- FastAPI routes and controllers
- Service layer business logic
- Persistence layer using Beanie / Motor
- Validation and error handling
- Test coverage for core schedule rules

## Phase 2: Frontend Implementation and API Integration

Build the timetable UI and connect it to the backend APIs from Phase 1.

### Frontend Scope

- Create the timetable dashboard, weekly view, and current task display.
- Build the timeline editor with drag-and-drop, resizing, duplication, and deletion.
- Implement template editing, custom-day detaching, and reattachment flows.
- Add responsive layouts, loading states, empty states, and error states.
- Integrate all UI actions with backend APIs instead of local-only state.
- Add optimistic updates where useful for editing workflows.
- Wire up forms, dialogs, and notifications for timetable interactions.

### Frontend Deliverables

- Weekly planner pages and reusable timetable components
- Timeline editor UI
- Dashboard cards and schedule summaries
- API client integration layer
- Form and dialog interactions
- State handling for loading, syncing, and errors

---

# 12. API Design

## Get Today's Schedule

```
GET

/api/timetable/today
```

---

## Get Weekly Schedule

```
GET

/api/timetable/week
```

---

## Get Template

```
GET

/api/templates/{id}
```

---

## Update Template

```
PUT

/api/templates/{id}
```

---

## Create Task

```
POST

/api/tasks
```

---

## Update Task

```
PUT

/api/tasks/{id}
```

---

## Delete Task

```
DELETE

/api/tasks/{id}
```

---

## Detach Day

```
POST

/api/days/{day}/detach
```

---

## Reattach Day

```
POST

/api/days/{day}/reattach
```

---

# 13. Business Rules

## Rule 1

Every day must be linked to a template by default.

---

## Rule 2

Editing a template updates every linked day.

---

## Rule 3

Custom days are independent.

---

## Rule 4

Users can reattach custom days to templates.

---

## Rule 5

No overlapping tasks.

---

## Rule 6

Tasks are ordered by start time.

---

## Rule 7

Support overnight tasks.

Example

```
23:00

↓

01:00
```

---

# 14. Future Features

## Notifications

Notify users before tasks begin.

Examples

- 5 minutes before
- 10 minutes before
- 30 minutes before

---

## Focus Mode

Displays only

- Current Task
- Next Task

---

## Pomodoro Timer

Start a timer directly from any task.

---

## Weekly Analytics

Examples

```
Study

18 hrs

Office

50 hrs

Fitness

5 hrs

Sleep

45 hrs
```

---

## Habit Streaks

Examples

```
Gym

21 Days

English

18 Days

DSA

32 Days
```

---

## AI Suggestions

Analyze unused time and suggest productive activities.

Example

```
You have

45 minutes free

Suggested

German Practice
```

---

# 15. Recommended Tech Stack

## Frontend

- React 19
- TypeScript
- Vite
- Tailwind CSS v4
- shadcn/ui with Radix primitives
- Framer Motion
- React Router v7
- Zustand
- React Hook Form
- Zod
- date-fns
- Recharts
- lucide-react
- sonner
- cmdk

---

## Backend

- FastAPI
- Pydantic v2
- MongoDB
- Motor
- Beanie
- PyMongo
- python-jose
- passlib / bcrypt
- python-dotenv
- pydantic-settings

---

# 16. Long-Term Vision

The Time Table module should become the central scheduling engine of Career OS.

Future integrations include:

- Dashboard
- Categories
- Goal Tracking
- Study Planner
- Interview Preparation
- Habit Tracking
- AI Coach
- Analytics
- Notification System
- Focus Sessions

The architecture should be modular, scalable, and reusable so future features can be built without redesigning the database or API structure.
