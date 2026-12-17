---
type: API Resource
title: Queries and Reports
description: Saved and ad-hoc filterable queries across issues, projects, time entries, and users.
tags: [queries, filters, reports, sql]
timestamp: 2026-09-02T23:38:09+00:00
source_files:
  - app/models/query.rb
  - app/models/issue_query.rb
  - app/models/project_query.rb
  - app/models/time_entry_query.rb
  - app/controllers/queries_controller.rb
  - app/helpers/queries_helper.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are there query complexity or join-count limits to prevent expensive user-saved IssueQuery filters on large custom-field tables?"
---

# Responsibilities

`Query` is the STI base class for saved and session-backed filter/column/grouping definitions (`IssueQuery`, `ProjectQuery`, `ProjectAdminQuery`, `TimeEntryQuery`, `UserQuery`). It translates user-selected operators, values, custom-field filters, and `QueryColumn` definitions into ActiveRecord scopes and SQL `WHERE` / `ORDER BY` / `GROUP BY` clauses. `QueriesController` handles saving, updating, and deleting public/private queries and redirecting back to the owning resource controller, while `QueriesHelper` renders the filter builder and tabular results.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `QueryColumn` | Defines a selectable, sortable, or groupable column on a query. |
| `TimestampQueryColumn` | Specialized column for timestamp grouping and formatting. |
| `WatcherQueryColumn` | Specialized column for issue watcher filtering/display. |
| `QueriesController#create` | Persists a new saved query and redirects to its target list. |
| `QueriesController#filter` | Returns dynamic filter option values (e.g., via AJAX). |

# Dependencies

* **Custom Fields**: [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md) (`CustomField#query_filter_options`).
* **Export & Sort**: [Export and Pagination](../modules/export-and-pagination.md) (`SortCriteria`, `CSV`, `PDF`).
* **Consumers**: [Issues and Workflows](issues-and-workflows.md), [Projects and Memberships](projects-and-memberships.md), [Time Tracking and Enumerations](timelog-and-enumerations.md).

# Gotchas

* **Invalid custom field filter parameters**: Malformed filter values for custom fields must be handled gracefully via `Query::StatementInvalid` / controller rescue rather than raising unhandled 500 errors (`66fc9f463`).
* **Hour-format filter parsing**: `IssueQuery` `estimated_hours` and `spent_time` filters accept `0:45 h` duration syntax (`24bd4ad56`).

# Citations

1. `66fc9f463` — Gracefully handle invalid query parameters for custom fields (#35312).
2. `24bd4ad56` — Enable `estimated_hours` and `spent_time` filters of `IssueQuery` to use `0:45 h` format (#43968).
