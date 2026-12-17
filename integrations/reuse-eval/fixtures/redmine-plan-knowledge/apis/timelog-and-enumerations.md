---
type: API Resource
title: Time Tracking and Enumerations
description: Time entry logging, project-level activity overrides, and STI enumerations.
tags: [timelog, time-entries, enumerations, activities]
timestamp: 2026-06-20T10:30:20+00:00
source_files:
  - app/models/time_entry.rb
  - app/models/time_entry_activity.rb
  - app/models/enumeration.rb
  - app/controllers/timelog_controller.rb
  - app/helpers/timelog_helper.rb
  - app/views/timelog/index.html.erb
generated_by: catalogify/0.10.1
open_questions:
  - "How are project-level TimeEntryActivity overrides reconciled when a global activity is renamed or deactivated?"
---

# Responsibilities

`TimeEntry` records hours logged against a `Project` (and optionally an `Issue`), categorized by `TimeEntryActivity` (an STI subclass of `Enumeration` alongside `IssuePriority` and `DocumentCategory`). `TimelogController` and `TimelogHelper` provide HTML/API CRUD, bulk editing, CSV/Atom exports, and multi-criteria time reports (`app/views/timelog/`), backed by `TimeEntryQuery`. `TimeEntry` also includes `acts_as_webhookable` to emit webhook events on time-entry changes.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `TimeEntry.visible_condition` | Builds SQL visibility conditions for time entries based on user permissions. |
| `TimeEntry.find_with_preloads` | Preloads associations for time entry lists and APIs. |
| `TimeEntry#editable_by?` | Enforces `:edit_time_entries` vs. `:edit_own_time_entries` permissions. |
| `TimeEntry#hours=` | Parses flexible hour strings (`1h30m`, `1:30`, `1,5`, `1.5`). |
| `TimelogController#index` | Lists/exports time entries using `TimeEntryQuery`. |
| `TimelogController#report` | Aggregates hours by project, user, activity, or custom fields. |

# Dependencies

* **Queries & Custom Fields**: [Queries and Reports](queries-and-reports.md) (`TimeEntryQuery`), [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md) (`TimeEntryCustomField`).
* **Webhooks**: [Webhooks and Notifications](webhooks-and-notifications.md) (`acts_as_webhookable` in `6bc29c40f`, `d43437161`).

# Gotchas

* **Hour input parsing**: `TimeEntry#hours` accepts `1h30m`, `1:30`, `1,5`, and `1.5` (where `1.5` means 1h30m, not 1h50m) (`4cbe6b626`).
* **Own vs. all edit permissions**: Editing/deleting time entries splits `:edit_time_entries` from `:edit_own_time_entries` (`993b60d61`).
* **Parent-project rollup**: Time tracking views and reports propagate across subprojects (`200842ba5`).

# Citations

1. `4cbe6b626` — Accept multiple duration formats for `TimeEntry#hours` (#975, #947).
2. `993b60d61` — Split `:edit_time_entries` and `:edit_own_time_entries` permissions (#859).
3. `200842ba5` — Propagates time tracking to the parent project (#433).
4. `6bc29c40f` — Adds webhook events for time entries (#29664).
5. `d43437161` — Moves webhook implementation to `acts_as_webhookable` (#29664).
