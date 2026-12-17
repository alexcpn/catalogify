---
type: Data Model
title: Core Domain Models
description: Overview of Redmine's primary ActiveRecord entities, STI hierarchies, and Setting persistence.
tags: [data, models, activerecord, sti, settings]
timestamp: 2026-09-06T07:05:48+00:00
source_files:
  - app/models/issue.rb
  - app/models/project.rb
  - app/models/user.rb
  - app/models/journal.rb
  - app/models/custom_value.rb
  - app/models/setting.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Which STI tables (principals/users, custom_fields, enumerations, queries, repositories) have the highest query-plan sensitivity on MySQL vs. PostgreSQL?"
---

# Responsibilities

Redmine's relational data model centers on `Project`, `Issue`, `User` (STI under `Principal`), `Journal` / `JournalDetail`, `CustomValue`, and `Setting`. Note that `config/application.rb` enables `config.active_record.store_full_sti_class = true` and `default_timezone = :local`, and configures `yaml_column_permitted_classes` for serialized columns (`Query#filters`, `Webhook#events`, `Setting#value`).

# Core Entity Relationships

| Model | Role | Key Associations |
| --- | --- | --- |
| `Project` | Top-level tenant/container (nested set) | `has_many :issues, :members, :enabled_modules, :repositories, :versions` |
| `Issue` | Tracked work item (nested set subtasks) | `belongs_to :project, :tracker, :status, :author, :assigned_to`; `has_many :journals, :relations, :time_entries` |
| `User` | Authenticated `Principal` (STI `users` table) | `has_many :members, :tokens, :email_addresses, :webhooks` |
| `Journal` | Polymorphic audit log & comment (`journalized`) | `has_many :details` (`JournalDetail`) |
| `CustomValue` | Polymorphic custom field value (`customized`) | `belongs_to :custom_field` |
| `Setting` | Key-value runtime configuration backed by `settings` table | Class-level dynamic accessors (`Setting.<name>`) |

# Dependencies

* **Verticals**: [Issues and Workflows](../apis/issues-and-workflows.md), [Projects and Memberships](../apis/projects-and-memberships.md), [Users, Authentication, and OAuth2](../apis/users-auth-and-oauth2.md).
* **Framework**: [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md), [Routing and Settings](../operations/routing-and-settings.md).

# Gotchas

* **PostgreSQL `GROUP BY` strictness**: `Issue` aggregate/subtask queries must satisfy PostgreSQL's strict `GROUP BY` rules (`2bec5b6e3`).
* **YAML-serialized columns**: Rails `yaml_column_permitted_classes` in `config/application.rb` restricts which classes can be deserialized from `settings`, `queries`, and `webhooks`.

# Citations

1. `2bec5b6e3` — Revert r24229 due to `PG::GroupingError` on PostgreSQL (#43619).
