---
type: API Resource
title: Issues and Workflows
description: Issue lifecycle, trackers, statuses, workflow permissions/transitions, journals, and UI/API endpoints.
tags: [issues, workflows, journals, trackers, api]
timestamp: 2026-09-06T07:05:48+00:00
source_files:
  - app/models/issue.rb
  - app/models/issue_status.rb
  - app/models/tracker.rb
  - app/models/workflow_rule.rb
  - app/models/journal.rb
  - app/controllers/issues_controller.rb
  - app/helpers/issues_helper.rb
  - app/views/issues/index.html.erb
  - app/views/issues/show.html.erb
generated_by: catalogify/0.10.1
open_questions:
  - "Which parent-issue rollup calculations (dates, done_ratio, estimated_hours) are synchronous vs. deferred when bulk-updating subtasks?"
---

# Responsibilities

`Issue` is Redmine's core work-item model, using nested sets (`parent_id`/`lft`/`rgt`) for subtask hierarchies, `Tracker` and `IssueStatus` for classification, `WorkflowRule` (`WorkflowTransition` / `WorkflowPermission`) for role- and tracker-scoped field editability and status transitions, and `Journal` / `JournalDetail` for audit history and notes. `IssuesController` serves HTML, JSON/XML (`.api.rsb`), PDF, and CSV endpoints, delegating list/filter state to `IssueQuery`, rendering via `IssuesHelper` and `app/views/issues/`, and triggering `Webhook` deliveries.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Issue.visible_condition` | Builds SQL visibility conditions scoped by user roles and `is_private`. |
| `Issue.find_with_preloads` | Loads issues with associations preloaded for list/API rendering. |
| `Issue#editable?` | Checks whether a user can edit the issue or add notes. |
| `Issue#visible_custom_field_values` | Returns custom field values visible to the given user. |
| `IssuesController#index` | Lists/exports filtered issues via `IssueQuery` (`index.html.erb`, `index.api.rsb`). |
| `IssuesController#show` | Displays issue details, journals, relations, and subtasks (`show.html.erb`, `show.api.rsb`). |
| `IssuesController#bulk_edit` | Renders bulk-edit form for multiple selected issues. |
| `IssuesController#bulk_update` | Applies batch attribute/status/custom-field updates across selected issues. |

# Dependencies

* **Base & Framework**: [ApplicationController and Base Helpers](../modules/application-controller-and-helpers.md), [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md), [Wiki Formatting and Macros](../modules/wiki-formatting-and-macros.md).
* **Related Verticals**: [Projects and Memberships](projects-and-memberships.md), [Queries and Reports](queries-and-reports.md), [Time Tracking and Enumerations](timelog-and-enumerations.md), [Webhooks and Notifications](webhooks-and-notifications.md).
* **Co-change**: `app/models` and `app/controllers` change together at 2.3x lift, and `app/views` changes with `app/controllers` at 1.8x lift.

# Gotchas

* **PostgreSQL `GROUP BY` sensitivity**: Queries joining subtasks/totals in `Issue` must include all non-aggregated selected columns or risk `PG::GroupingError` on PostgreSQL (`2bec5b6e3`).
* **Parent done-ratio recalculation**: Changing `estimated_hours` on child issues must propagate `done_ratio` recalculation up to higher-level parent issues (`a62c38037`).
* **Subtask self-join optimization**: `Issue.load_visible_total_spent_hours` skips the nested-set self-join when none of the loaded issues have subtasks (`742dbb2a5`).
* **N+1 prevention in API and journal preloads**: `IssuesController` preloads API associations (`390314eff`), and `Issue#visible_journals_with_index` skips `email_address` preloading when Gravatar is disabled (`fff9a5516`).

# Citations

1. `2bec5b6e3` — Revert r24229 due to `PG::GroupingError` on PostgreSQL (#43619).
2. `a62c38037` — Revert r24223 that broke done ratio recalculation for higher-level parent issues (#43607).
3. `742dbb2a5` — Skip nested set self-join in `Issue.load_visible_total_spent_hours` when no issues have subtasks (#44409).
4. `390314eff` — Preload associations rendered by the issues API (#44364).
5. `fff9a5516` — Optimize `Issue#visible_journals_with_index` preload when Gravatar is disabled (#43934).
