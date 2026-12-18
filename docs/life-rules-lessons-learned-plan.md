# Life Rules & Lessons Learned Module — Implementation Plan

## Objective

Implement two new modules in the existing Career OS application:

1. **Life Rules**
2. **Lessons Learned**

Both modules should provide simple, clean CRUD functionality while following the existing project's architecture, coding standards, authentication, database patterns, API conventions, and UI design.

The implementation should reuse existing patterns from the **Goals & Plan** module wherever possible.

---

# Core Concepts

## Life Rules

Life Rules are principles that I personally decide to follow.

Examples:

- Don't waste time.
- Think long term.
- Protect my health.
- Build before consuming.
- Don't sacrifice long-term goals for short-term pleasure.

Definition:

> **Life Rules = How I choose to live.**

---

## Lessons Learned

Lessons Learned are experiences, observations, mistakes, or realizations that taught me something valuable.

The structure is:

> **Experience → Reflection → Lesson**

Example:

**Title:**  
Short-term pleasure can steal long-term progress

**Experience:**  
I noticed that certain activities give temporary pleasure but consume time and mental energy without moving my life forward.

**Lesson:**  
Protect my attention and prioritize long-term progress.

Definition:

> **Lessons Learned = What life has taught me.**

---

# Implementation Flow

Follow these steps in order:

1. Analyze requirements
2. Understand existing project implementation
3. Study Goals & Plan implementation
4. Create database design
5. Create backend implementation plan
6. Implement backend
7. Implement frontend UI
8. Integrate frontend APIs
9. Create JSON seed files
10. Create database seed/insert script
11. Test
12. Verify

Do not skip the analysis and planning stages.

---

# Step 1 — Analyze Existing Project

Before writing code, inspect the existing project.

Study:

- Frontend architecture
- Backend architecture
- Authentication
- User identification
- MongoDB configuration
- Beanie models
- API structure
- API client
- Existing CRUD implementations
- Goals & Plan module
- Sidebar implementation
- Modal/dialog components
- Form components
- Card components
- Button components
- Toast/notification system
- Loading states
- Error handling
- Search/filter patterns
- Seed scripts
- JSON seed files
- Reusable existing frontend components

The new modules must follow existing project conventions.

Do not introduce a new architecture unless the existing architecture cannot support the requirement.

---

# Step 2 — Database Design

Use MongoDB and Beanie following the existing project implementation.

Create two separate collections.

---

## 2.1 Life Rules Collection

Collection name:

`life_rules`

Document structure:

```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "title": "Don't waste time",
  "description": "Don't spend hours on things that don't contribute to the life I'm trying to build.",
  "category": "Discipline",
  "sort_order": 1,
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `_id` | ObjectId | Yes | Unique rule ID |
| `user_id` | String | Yes | Owner of the rule |
| `title` | String | Yes | Short rule title |
| `description` | String | Yes | Explanation of the rule |
| `category` | String | No | Life category |
| `sort_order` | Integer | Yes | Display ordering, auto-generated when creating |
| `created_at` | DateTime | Yes | Creation timestamp |
| `updated_at` | DateTime | Yes | Last update timestamp |

### Life Rule Categories

Initial categories can include:

- Discipline
- Mindset
- Career
- Health
- Money
- Relationships
- Time

Do not create a separate category collection for Life Rules in V1.

The existing **Skills** categories are separate from Life Rule categories.

---

# 2.2 Lessons Learned Collection

Collection name:

`lessons_learned`

Document structure:

```json
{
  "_id": "ObjectId",
  "user_id": "string",
  "title": "Short-term pleasure can steal long-term progress",
  "experience": "I noticed that certain activities give temporary pleasure but consume time and mental energy without moving my life forward.",
  "lesson": "Protect my attention and prioritize long-term progress.",
  "category": "Discipline",
  "experienced_at": "2026-08-29",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `_id` | ObjectId | Yes | Unique lesson ID |
| `user_id` | String | Yes | Owner |
| `title` | String | Yes | Lesson title |
| `experience` | String | Yes | What happened / what was experienced |
| `lesson` | String | Yes | What was learned |
| `category` | String | No | Life category |
| `experienced_at` | Date | No | Date of experience |
| `created_at` | DateTime | Yes | Creation timestamp |
| `updated_at` | DateTime | Yes | Last update timestamp |

---

# Step 3 — Database Indexes

Because all data is user-specific, queries must be optimized around `user_id`.

## Life Rules

Create a compound index:

```text
(user_id, sort_order)
```

This supports retrieving the user's rules in the correct order.

## Lessons Learned

Create:

```text
(user_id, experienced_at)
```

This supports retrieving lessons ordered by experience date.

If category filtering becomes a significant query later, consider:

```text
(user_id, category)
```

Do not add unnecessary indexes initially.

---

# Step 4 — User Ownership

All records must belong to an authenticated user.

Every Life Rule and Lesson Learned must contain:

```text
user_id
```

All database operations must be user-scoped.

Example:

```text
GET /life-rules
```

must only return the authenticated user's rules.

The API must never allow one user to access or modify another user's records.

Ownership must be verified for:

- GET single record
- UPDATE
- DELETE

---

# Step 5 — Backend Plan

Follow the project's existing backend architecture.

Before implementation identify whether the project uses:

- Routes/controllers
- Services
- Repositories
- Schemas
- Models

Then follow the same structure.

---

# Life Rules API

Use existing project API naming conventions.

Expected operations:

```text
GET     /api/life-rules
POST    /api/life-rules
GET     /api/life-rules/{rule_id}
PATCH   /api/life-rules/{rule_id}
DELETE  /api/life-rules/{rule_id}
```

---

# Lessons Learned API

Expected operations:

```text
GET     /api/lessons-learned
POST    /api/lessons-learned
GET     /api/lessons-learned/{lesson_id}
PATCH   /api/lessons-learned/{lesson_id}
DELETE  /api/lessons-learned/{lesson_id}
```

Before implementation, verify the project's existing API naming conventions and adjust these routes if necessary.

---

# Step 6 — Backend Validation

## Life Rules

### Title

- Required
- Trim whitespace
- Cannot be empty

### Description

- Required
- Trim whitespace
- Cannot be empty

### Category

- Optional

### Sort Order

- Integer
- Must not be negative
- Auto-generated on create if omitted
- Auto-generated if omitted

---

## Lessons Learned

### Title

- Required
- Trim whitespace
- Cannot be empty

### Experience

- Required
- Cannot be empty

### Lesson

- Required
- Cannot be empty

### Category

- Optional

### Experienced Date

- Optional

---

# Step 7 — Sidebar Changes

Current sidebar:

```text
Dashboard
Timetable
Goals & Plan
Skills
Profile
Settings
```

Update to:

```text
Dashboard
Timetable
Goals & Plan
📜 Life Rules
💡 Lessons Learned
Skills
Profile
Settings
```

Place both new modules directly below **Goals & Plan**.

Use the existing sidebar component.

Do not create a separate navigation system.

---

# Step 8 — Life Rules UI

## Page Header

Display:

```text
Life Rules

My principles for a better, stronger and happier life.
```

Top-right:

```text
+ Add Rule
```

---

## Rule Layout

Use a clean list-based design.

Avoid making Life Rules unnecessarily large cards.

Example:

```text
┌─────────────────────────────────────────────────────────────┐
│ 01  Don't waste time                              Discipline │
│     Don't spend hours on things that don't contribute       │
│     to the life I'm trying to build.                       │
│                                                             │
│                                      Edit        Delete     │
└─────────────────────────────────────────────────────────────┘
```

Each rule should display:

- Rule number/order
- Title
- Description
- Category
- Edit action
- Delete action

---

# Step 9 — Life Rules CRUD

## Create

Click:

```text
+ Add Rule
```

Open the existing project's preferred modal/drawer/form.

Fields:

```text
Rule Title
Description
Category
```

Buttons:

```text
Cancel
Save Rule
```

---

## Edit

Allow editing:

- Title
- Description
- Category

---

## Delete

Show confirmation before deletion.

Example:

```text
Delete Life Rule?

Are you sure you want to delete this rule?
This action cannot be undone.

Cancel
Delete
```

---

# Step 10 — Life Rules Search and Filter

Add search:

```text
Search life rules...
```

Search should search the rule title and description if supported by the existing frontend pattern.

Add category filtering:

```text
All
Discipline
Mindset
Career
Health
Money
Relationships
Time
```

Keep filtering simple.

---

# Step 11 — Life Rules Empty State

When there are no rules:

```text
No life rules yet.

Add the principles you want to live by.

+ Add Rule
```

Make the empty state consistent with the existing application.

---

# Step 12 — Lessons Learned UI

## Page Header

Display:

```text
Lessons Learned

Real experiences. Real lessons. So I don't forget.
```

Top-right:

```text
+ Add Lesson
```

---

# Step 13 — Lessons Learned Card

Lessons contain more information than rules, so use cards.

Example:

```text
┌────────────────────────────────────────────┐
│ 💡 Short-term pleasure can steal           │
│    long-term progress             29 Aug   │
│                                            │
│ What happened                              │
│ I noticed that certain activities give     │
│ temporary pleasure but consume time...     │
│                                            │
│ What I learned                             │
│ Protect my attention and prioritize        │
│ long-term progress.                        │
│                                            │
│ Discipline                    Edit  Delete  │
└────────────────────────────────────────────┘
```

Desktop:

- Prefer 3 cards per row if readable.
- Otherwise use 2 cards per row.

Mobile:

- One card per row.

---

# Step 14 — Lessons Learned CRUD

## Create

Fields:

```text
Title
What happened?
What I learned
Category
Experienced Date
```

Buttons:

```text
Cancel
Save Lesson
```

---

## Edit

Allow editing all fields.

---

## Delete

Show confirmation before deletion.

---

# Step 15 — Lessons Learned Search and Filter

Search:

```text
Search lessons...
```

Search should support:

- Title
- Experience
- Lesson

Category filter:

```text
All
Discipline
Mindset
Career
Health
Money
Relationships
Time
```

Keep this simple.

---

# Step 16 — Lessons Learned Empty State

Display:

```text
No lessons recorded yet.

Life teaches. Don't let the lessons disappear.

+ Add Lesson
```

---

# Step 17 — JSON Seed Data

Create:

```text
life-rules.json
lessons-learned.json
```

Use the project's existing seed-data structure.
`lessons-learned.json` should be empty in V1.

---

# Initial Life Rules

Create the following initial records:

## 1. Don't waste time

Category:

```text
Time
```

Description:

```text
Don't spend hours on things that don't contribute to the life I'm trying to build.
```

---

## 2. Build before consuming

Category:

```text
Discipline
```

Description:

```text
Spend more time creating than consuming.
```

---

## 3. Think long term

Category:

```text
Mindset
```

Description:

```text
Don't sacrifice my future for temporary pleasure.
```

---

## 4. Protect my health

Category:

```text
Health
```

Description:

```text
My body is one of my most important assets.
```

---

## 5. Don't negotiate with laziness

Category:

```text
Discipline
```

Description:

```text
If something important needs to be done, start.
```

---

## 6. Increase income before lifestyle

Category:

```text
Money
```

Description:

```text
Earn more before increasing unnecessary expenses.
```

---

## 7. Stay consistent

Category:

```text
Discipline
```

Description:

```text
A few bad days should never become a bad month.
```

---

## 8. Never stop learning

Category:

```text
Career
```

Description:

```text
Always keep improving my skills and knowledge.
```

---

## 9. Don't compare

Category:

```text
Mindset
```

Description:

```text
Don't compare my life with someone else's highlight reel.
```

---

## 10. Be disciplined

Category:

```text
Discipline
```

Description:

```text
Discipline today creates the life I want tomorrow.
```

---

# Step 18 — Initial Lessons Learned

Do not create fake personal experiences.

Only seed lessons that are explicitly intended as initial personal records.

`lessons-learned.json` should be empty in V1, and users can add lessons through the UI.

---

# Step 19 — Seed Script

Create database seed/insert scripts following the same approach used by Goals & Plan.

The script should:

1. Read the JSON file.
2. Connect using the existing database configuration.
3. Seed per authenticated user, matching the existing bootstrap pattern.
4. Insert records.
5. Auto-generate `sort_order` when omitted.
6. Avoid duplicate records.
7. Print useful success/error information.

Do not:

- Hardcode passwords
- Hardcode database credentials
- Hardcode connection strings
- Create duplicate records every time the script runs

---

# Step 20 — Frontend API Integration

Frontend must use the backend as the source of truth.

## Life Rules

```text
GET    → Load rules
POST   → Create rule
PATCH  → Update rule
DELETE → Delete rule
```

## Lessons Learned

```text
GET    → Load lessons
POST   → Create lesson
PATCH  → Update lesson
DELETE → Delete lesson
```

Do not hardcode database records in frontend components.

---

# Step 21 — Loading States

Both modules must handle:

- Initial loading
- Creating
- Updating
- Deleting
- Refreshing

Use existing project loading components/patterns.

---

# Step 22 — Error Handling

Handle:

- API errors
- Validation errors
- Network errors
- Unauthorized requests
- Record not found
- Delete failures

Use existing toast/error UI patterns.

Do not introduce a new notification system.

---

# Step 23 — Responsive Design

Both modules must work on:

- Desktop
- Laptop
- Tablet
- Mobile

Life Rules:

```text
Desktop → list
Mobile  → stacked list
```

Lessons Learned:

```text
Desktop → 2–3 columns
Tablet  → 2 columns
Mobile  → 1 column
```

Use existing responsive breakpoints.

---

# Step 24 — Important Architecture Rules

## Reuse Existing Code

Before creating new components, check for reusable:

- Buttons
- Cards
- Dialogs
- Forms
- Inputs
- Selects
- Toasts
- Loading components
- Empty states
- Existing Goals & Plan page patterns

---

## Do Not Refactor Unrelated Code

Only modify files required for:

- Life Rules
- Lessons Learned
- Sidebar navigation
- Shared components when genuinely necessary

Do not refactor unrelated modules.

---

## Do Not Add Unnecessary Dependencies

Use the existing dependencies.

Do not install a new library unless it is genuinely required.

---

# Step 25 — Testing

Test Life Rules:

- Create
- Read
- Update
- Delete
- Search
- Filter
- Validation
- Empty state
- Loading
- Error handling
- User ownership

Test Lessons Learned:

- Create
- Read
- Update
- Delete
- Search
- Filter
- Validation
- Empty state
- Loading
- Error handling
- User ownership

---

# Step 26 — Final Verification

Verify:

### Navigation

- [ ] Life Rules appears below Goals & Plan
- [ ] Lessons Learned appears below Life Rules
- [ ] Skills remains below them
- [ ] Existing navigation still works

### Life Rules

- [ ] Page loads
- [ ] Rules load from API
- [ ] Add Rule works
- [ ] Edit Rule works
- [ ] Delete Rule works
- [ ] Search works
- [ ] Category filter works
- [ ] Empty state works
- [ ] Responsive UI works

### Lessons Learned

- [ ] Page loads
- [ ] Lessons load from API
- [ ] Add Lesson works
- [ ] Edit Lesson works
- [ ] Delete Lesson works
- [ ] Search works
- [ ] Category filter works
- [ ] Empty state works
- [ ] Responsive UI works

### Database

- [ ] Life Rules collection created
- [ ] Lessons Learned collection created
- [ ] Required indexes created
- [ ] User ownership implemented
- [ ] JSON seed files created
- [ ] Seed script created
- [ ] Duplicate seeding handled

### Quality

- [ ] Backend starts successfully
- [ ] Frontend starts successfully
- [ ] Existing tests pass
- [ ] New tests pass where applicable
- [ ] Linting passes
- [ ] Type checking passes
- [ ] Production build passes
- [ ] No unrelated functionality is broken
- [ ] No unnecessary dependencies added

---

# Final Architecture

The final Career OS structure should conceptually be:

Career OS

├── Dashboard
├── Timetable
├── Goals & Plan
├── Life Rules
├── Lessons Learned
├── Skills
├── Profile
└── Settings

MongoDB:

├── users
├── goal_cards
├── life_rules
├── lessons_learned
└── existing skill-related collections

---

# Final Development Flow

Analyze

↓

Understand Existing Project

↓

Study Goals & Plan Implementation

↓

Database Design

↓

Backend Plan

↓

Backend Implementation

↓

Life Rules UI

↓

Lessons Learned UI

↓

API Integration

↓

JSON Seed Data

↓

Seed Script

↓

Testing

↓

Final Verification

**Keep the implementation simple, clean, consistent, and maintainable.**

Do not over-engineer the V1.
