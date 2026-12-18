# Goals & Plan Module - Implementation Requirement

## Objective

Implement a new **Goals & Plan** module in the existing application.

The module should be user-scoped: each authenticated user can view, create, edit, and delete their own goal cards. The implementation must follow the existing project's architecture, coding standards, UI patterns, database conventions, and API structure.

---

## Step 1 - Analyze the Requirements

Before implementation, identify:

* Required frontend changes
* Required backend changes
* Required database changes
* Required API endpoints
* Required JSON seed data
* Required functionality
* Existing components that can be reused
* Any potential edge cases

Do not make assumptions where the existing project already provides a pattern.

---

## Step 2 - Understand the Existing Project

Before making any changes:

* Analyze the existing project structure.
* Understand the frontend architecture.
* Understand the backend architecture.
* Understand the database structure and ORM/database-access approach.
* Review existing API patterns.
* Review existing frontend component patterns.
* Review existing form/edit/delete patterns.
* Review existing coding standards and naming conventions.
* Review how sidebar navigation is implemented.
* Review how similar modules/pages are implemented.

The new module must follow the existing project's conventions rather than introducing unnecessary new patterns.

---

## Step 3 - Create the Database Plan

Design the database changes required for the Goals & Plan module.

### Proposed database design

The app uses MongoDB with Beanie documents, so the Goals & Plan module should follow the same document-based approach.

Collection name:

* `goal_cards`

Document fields:

* `user_id: str`
* `title: str`
* `goal_items: list[str]`
* `sort_order: int`
* `created_at: datetime`
* `updated_at: datetime`

Field notes:

* `user_id` scopes every goal card to the authenticated user.
* `title` stores the editable card heading, such as `2026` or `---- Life`.
* `goal_items` stores the goal content as a list of bullet items.
* `sort_order` preserves display order in the UI.

Recommended indexes:

* `("user_id", 1), ("sort_order", 1)` for ordered per-user reads
* `("user_id", 1), ("title", 1)` if we decide to enforce unique headings per user

Constraints:

* Every card must belong to exactly one user.
* Goal cards must be queryable and editable only by their owner.
* Seeded default cards should only be inserted if that user does not already have goal cards.

Before implementation, verify that the proposed schema fits the existing database architecture.

---

## Step 4 - Create the Backend Plan

Define the backend implementation before writing code.

Include:

* Database model/entity
* Repository/data-access layer, if applicable
* Service/business-logic layer, if applicable
* API routes/endpoints
* Request/response schemas
* Validation
* Error handling
* CRUD operations
* Authentication/authorization requirements, if applicable

The backend should support at minimum:

* Get goals
* Create a goal
* Update a goal
* Delete a goal

### Proposed backend design

Model / entity:

* `GoalCard` Beanie document

Repository layer:

* `GoalCardRepository` for user-scoped CRUD and ordered listing

Service layer:

* `GoalCardService` for validation, ownership checks, ordering, and seed-safe initialization

Controller layer:

* `GoalCardController` to convert service operations into HTTP responses

API routes:

* `GET /api/goals` - list all goal cards for the current user
* `POST /api/goals` - create a new goal card
* `GET /api/goals/{goal_id}` - fetch one goal card
* `PATCH /api/goals/{goal_id}` - update a goal card
* `DELETE /api/goals/{goal_id}` - delete a goal card

Request / response shapes:

* Create request should accept required `title` and `goal_items`, and optionally `sort_order`
* Update request should accept partial updates for `title`, `goal_items`, and `sort_order`
* Response should include `id`, `user_id`, timestamps, and all editable fields

Validation:

* `title` cannot be empty
* `goal_items` should be a non-empty list of non-empty strings
* `sort_order` must be a non-negative integer
* All operations must be limited to the current authenticated user

Error handling:

* 404 when a goal card does not exist or does not belong to the current user
* 400 for validation failures
* 409 only if we decide to enforce unique card titles per user

Auth / authorization:

* All goal endpoints should use the existing authenticated user dependency, matching the rest of the app

---

## Step 5 - Implement the Backend

Implement the backend according to the approved plan.

Requirements:

* Follow existing project architecture.
* Reuse existing utilities and patterns where possible.
* Follow existing naming conventions.
* Add proper validation.
* Add appropriate error handling.
* Do not introduce unnecessary dependencies.
* Ensure the API works correctly before moving to frontend integration.

---

## Step 6 - Implement the Frontend UI

Add the new **Goals & Plan** option to the sidebar.

### Sidebar

Add:

**Goals & Plan**

Place it **directly below the existing TimeTable option**.

The new page should follow the existing application's sidebar, layout, typography, spacing, responsive behavior, and design system.

### Goals & Plan Page

At the top/center of the page, display the following heading:

### MY Life Goals and Plan

Supporting text:

> I will soon achieve it.

### Goal Cards

Below the heading, display the goals as cards.

The layout should contain:

* **3 cards per row** on large screens.
* Fully responsive layout for smaller screens.
* Consistent card spacing and sizing.
* Use the existing project's card/UI components where possible.

The page should load the current user's goal cards from the backend, render them in sort order, and allow more than six cards if the user creates them.

### Goal Card Functionality

Each card must support:

#### 1. Edit

The user should be able to edit:

* Card heading/year
* Card content/goals

Editing should use the existing project's preferred UI pattern, such as an edit modal, drawer, or inline editing.

#### 2. Delete

The user should be able to delete a goal card.

Before permanently deleting a card, show an appropriate confirmation dialog if that is consistent with the existing application.

#### 3. Create/Add

Provide an appropriate way to add a new goal card.

The implementation should not artificially limit the user to only a fixed number of cards.

---

## Initial Goal Data

Use the following content as the initial seed data for new user accounts.

### 2026 - Foundation

* Become stronger technically
* Target 12-15 LPA
* Maintain excellent physique
* Improve English / communication
* Keep Aetherius alive

### 2027 - Acceleration

* Strong product-company role
* Target 15-25+ LPA
* First meaningful Aetherius revenue
* Start aggressively targeting international opportunities
* Start posting / sharing knowledge

### 2028 - Expansion

* International role / relocation
* Senior-level engineering trajectory
* Aetherius becomes a serious business
* Technical content + speaking
* Multiple income sources

### 2029 - Expansion

* International role / relocation
* Senior-level engineering trajectory
* Aetherius becomes a serious business
* Technical content + speaking
* Multiple income sources

### 2030 - Leverage

* International career / business
* Company with real scale
* Conferences / large audiences
* Financial independence
* Mentor / leader / founder identity

### ---- Life

Create the sixth card as an initially empty/future-life card.

---

## Step 7 - Integrate the Frontend with the API

Connect the frontend to the backend APIs.

The frontend must:

* Fetch goals from the backend.
* Display goals dynamically.
* Create goals through the API.
* Edit goals through the API.
* Delete goals through the API.
* Handle loading states.
* Handle API errors.
* Update the UI after successful mutations.
* Avoid hardcoded goal data after initial database seeding.

The frontend should use the project's existing API/client/service pattern.

---

## Step 8 - Create the JSON Seed File

Based on the initial goal data above, create a JSON file containing the seed data.

The JSON structure must match the final database model and backend requirements.

The JSON should contain the six initial goal records:

* 2026
* 2027
* 2028
* 2029
* 2030
* ---- Life

Do not duplicate or maintain separate data structures unnecessarily.

---

## Step 9 - Create Database Seed/Insert Script

Create a script that reads the JSON seed file and inserts the data into the database.

Requirements:

* Use the project's existing database connection/configuration.
* Follow existing scripts and conventions.
* Make the script safe to execute.
* Handle duplicate records appropriately.
* Provide useful success/error output.
* Do not hardcode database credentials.
* Do not hardcode connection strings.

---

## Important Engineering Requirements

### Follow Existing Architecture

Do not redesign the application.

First understand the existing implementation and then integrate the new module into it.

### Reuse Existing Components

Before creating new components, check whether the project already has reusable:

* Cards
* Buttons
* Modals
* Forms
* Dialogs
* Toasts
* API clients
* Loading states
* Error handling
* Sidebar components

### Avoid Unnecessary Changes

Only modify files that are required for this feature.

Do not refactor unrelated code.

### Responsive Design

The Goals & Plan page must work properly on:

* Desktop
* Laptop
* Tablet
* Mobile

The desktop layout should display **3 cards per row**.

### Data Source

The final frontend must use the database/backend as the source of truth.

Do not leave the initial goal data hardcoded in the frontend.

---

## Final Verification

After implementation, verify the complete flow:

1. Sidebar displays **Goals & Plan** below **TimeTable**.
2. Goals & Plan page loads successfully.
3. Heading and supporting text are displayed.
4. Goal cards are displayed from backend data.
5. Cards are arranged 3 per row on desktop.
6. Goal data comes from the backend/database.
7. Create functionality works.
8. Edit heading works.
9. Edit goal content works.
10. Delete functionality works.
11. API validation works.
12. Loading/error states work.
13. JSON seed file exists.
14. Database insertion script works.
15. Existing application functionality is not broken.
16. No unnecessary dependencies or architectural changes were introduced.

Before finishing, run the appropriate existing:

* Backend tests
* Frontend tests
* Linting
* Type checking
* Build
* Database migration/seed checks

Fix any issues introduced by this implementation.

---

## Expected Development Approach

**Analyze -> Understand Existing Code -> Plan DB -> Plan Backend -> Implement Backend -> Implement UI -> Integrate APIs -> Create JSON -> Create Seed Script -> Test -> Verify**

Do not skip the analysis/planning stages.

---

## Open Questions

1. Should the initial goal cards be seeded automatically for every new user at account creation, or only once when the user first opens the Goals & Plan page?
2. Do you want card titles to be unique per user, or should duplicate titles be allowed if the user wants multiple cards with the same heading?
3. Should goal content stay as bullet-item arrays only, or do you want freeform multiline text support in addition to bullets?
