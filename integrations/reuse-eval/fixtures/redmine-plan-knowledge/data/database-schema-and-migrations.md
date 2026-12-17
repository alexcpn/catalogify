---
type: Data Model
title: Database Schema and Migrations
description: ActiveRecord base conventions and db/migrate/ schema evolution across PostgreSQL, MySQL, and SQLite.
tags: [data, migrations, schema, postgresql, mysql, sqlite]
timestamp: 2026-09-07T14:19:16+00:00
source_files:
  - app/models/application_record.rb
  - db/migrate/017_create_settings.rb
  - db/migrate/20250423065135_create_reactions.rb
  - db/migrate/20250530185658_ensure_wiki_tablesort_setting_is_stored_in_db.rb
  - db/migrate/20250611092155_create_doorkeeper_tables.rb
  - db/migrate/20251007073256_create_webhooks.rb
  - db/migrate/20260319062845_add_index_to_users_lower_login_on_postgres_and_sqlite.rb
  - db/migrate/20260320090000_ensure_default_issue_start_date_to_creation_date_is_stored_in_db.rb
  - db/migrate/20260520164915_add_private_by_default_to_trackers.rb
  - db/migrate/20260827002435_delete_orphaned_workflow_rules_of_custom_fields.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Why does the repository maintain 328 incremental migrations without a checked-in db/schema.rb?"
---

# Responsibilities

`db/migrate/` contains 328 ActiveRecord migrations (from early numbered migrations like `017_create_settings.rb` through Rails 8.0 timestamped migrations) that define Redmine's relational schema across PostgreSQL, MySQL 8.4, and SQLite3. `ApplicationRecord` serves as the abstract base class for all models, customizing `human_attribute_name` to resolve Redmine `field_*` I18n keys.

# Schema Patterns & Recent Migrations

| Migration | Purpose |
| --- | --- |
| `20250423065135_create_reactions.rb` | Adds polymorphic `reactions` table (`reactable_type`, `reactable_id`, `user_id`). |
| `20250611092155_create_doorkeeper_tables.rb` | Adds OAuth2 provider tables (`oauth_applications`, `oauth_access_grants`, `oauth_access_tokens`). |
| `20251007073256_create_webhooks.rb` | Adds `webhooks` and `projects_webhooks` join table. |
| `20260520164915_add_private_by_default_to_trackers.rb` | Adds `is_private_by_default` flag to `trackers`. |
| `20260827002435_delete_orphaned_workflow_rules_of_custom_fields.rb` | Cleans up orphaned `WorkflowPermission` rows left by deleted issue custom fields. |

# Dependencies

* **Settings Coupling**: [Routing and Settings](../operations/routing-and-settings.md) (`config/settings.yml` default changes require companion migrations).
* **CI Matrix**: [CI Pipelines](../operations/ci-pipelines.md) tests every migration and query against `postgresql`, `mysql2`, and `sqlite3`.
* **Co-change**: `db/migrate` changes together with `app/models` at 2.2x lift and `test/unit` at 2.7x lift.

# Gotchas

* **Persist old defaults when changing `config/settings.yml`**: Changing a setting's default for new installs requires a data migration (e.g., `20250530185658_ensure_wiki_tablesort_setting_is_stored_in_db.rb`, `20260320090000_ensure_default_issue_start_date_to_creation_date_is_stored_in_db.rb`) so existing installations do not silently flip behavior (`86f167674`, `92ff4b12d`).
* **Database-specific index migrations**: Functional indexes such as `lower(login)` on `users` must be gated to PostgreSQL and SQLite (`7709ac34d`), and index add/remove calls must check `index_exists?` / `if_not_exists` (`78055a4a0`).
* **Orphaned workflow rules**: Deleting an `IssueCustomField` required a cleanup migration to purge orphaned `workflow_rules` rows (`be05562f7`).

# Citations

1. `86f167674` — Revert r23811 around `Setting` table persistence (#31531).
2. `92ff4b12d` — Persist default `default_issue_start_date_to_creation_date` setting for new installs (#43895).
3. `7709ac34d` — Add index to `users` `lower(login)` only for PostgreSQL and SQLite (#43838).
4. `78055a4a0` — Add/remove indexes only if exists / not exists (#43838).
5. `be05562f7` — Fix orphaned workflow field permissions after deleting an issue custom field (#44366).
