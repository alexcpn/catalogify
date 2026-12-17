---
type: Module
title: Export and Pagination
description: Handles CSV/PDF export, cursor/offset pagination, and multi-column sorting.
tags: [lib, export, csv, pdf, pagination]
timestamp: 2026-09-06T04:45:36+00:00
source_files:
  - lib/redmine/export/csv.rb
  - lib/redmine/export/pdf.rb
  - lib/redmine/pagination.rb
  - lib/redmine/sort_criteria.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are there memory or row-count limits enforced on synchronous CSV/PDF exports for large issue queries?"
---

# Responsibilities

`Redmine::Export::CSV` and `Redmine::Export::PDF` format query results, issues, and reports for download. `Redmine::Pagination` provides `Paginator` and controller/view helpers (`paginate`, `pagination_links_full`) used across index endpoints, while `Redmine::SortCriteria` parses and normalizes multi-column sort parameters into SQL `ORDER BY` clauses.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::Pagination::Paginator` | Computes page offsets, counts, and linked page windows. |
| `Redmine::Pagination#paginate` | Controller helper returning `[paginator, scope]` for a relation or count. |
| `Redmine::Pagination::Helper#pagination_links_full` | Renders pagination controls and per-page links. |
| `Redmine::SortCriteria#sort_clause` | Converts validated sort keys into SQL order expressions. |
| `Redmine::SortCriteria#add!` | Prepends or updates a sort criterion. |

# Dependencies

* **Included in**: [ApplicationController and Base Helpers](application-controller-and-helpers.md) (`include Redmine::Pagination`).
* **Used by**: [Issues and Workflows](../apis/issues-and-workflows.md), [Queries and Reports](../apis/queries-and-reports.md), [Projects and Memberships](../apis/projects-and-memberships.md), and [Time Tracking and Enumerations](../apis/timelog-and-enumerations.md).

# Gotchas

* **CSV field separator configurability**: CSV export dialogs support user-selected field separators (`6a7f2536b`).
* **Rails 8 deprecation compatibility**: Pagination migrated from removed `ActiveSupport::Deprecation.warn` to custom deprecators (`9d5007527`).

# Citations

1. `6a7f2536b` — Add field separator option to CSV export dialog (#37621).
2. `9d5007527` — Replaces removed `ActiveSupport::Deprecation.warn` with custom deprecators (#41141, #36320).
