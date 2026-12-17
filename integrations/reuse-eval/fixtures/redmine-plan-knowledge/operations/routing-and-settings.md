---
type: Configuration
title: Routing and Settings
description: HTTP route table, config/settings.yml defaults, and Redmine::Configuration YAML loading.
tags: [config, routes, settings, configuration]
timestamp: 2026-09-14T06:26:01+00:00
source_files:
  - config/routes.rb
  - config/settings.yml
  - config/configuration.yml.example
  - config/icon_source.yml
  - lib/redmine/configuration.rb
  - app/models/setting.rb
generated_by: catalogify/0.10.1
open_questions:
  - "How does Setting.check_cache synchronize setting updates across multiple application server processes?"
---

# Responsibilities

`config/routes.rb` defines all HTTP routes for HTML, REST API, Atom feeds, OAuth2 (`use_doorkeeper`), context menus, imports, webhooks, and reactions. `config/settings.yml` declares runtime application settings, their types (`int`, `serialized`), defaults, and `security_notifications: 1` flags, which `Setting` persists in the database `settings` table and exposes as class methods. `Redmine::Configuration` loads deployment-level YAML (`config/configuration.yml`, e.g., `secret_token`, SCM paths, email delivery) without storing secrets in git.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::Configuration.load` | Loads `config/configuration.yml` environment settings. |
| `Redmine::Configuration#[]` | Reads a deployment configuration key. |
| `Setting.set_all_from_params` | Validates and persists admin settings form submissions. |
| `Setting.check_cache` | Refreshes in-process cached settings when the DB timestamp advances. |

# Dependencies

* **Schema**: [Database Schema and Migrations](../data/database-schema-and-migrations.md).
* **Controllers**: [ApplicationController and Base Helpers](../modules/application-controller-and-helpers.md), [Webhooks and Notifications](../apis/webhooks-and-notifications.md).

# Gotchas

* **Plugin attachment routing constraint**: A security fix for CVE-2022-44030 broke plugin attachments until `config/routes.rb` introduced a dynamic routing constraint modifiable by plugins (`c17b42509`).
* **Default changes in `config/settings.yml`**: Changing a default value in `config/settings.yml` affects unpersisted settings unless a migration writes the prior default to `settings` (`f34f62a33`, `86f167674`).
* **Security notifications on setting changes**: Critical settings (`webhooks_enabled`, `login_required`, `twofa`, `password_min_length`) carry `security_notifications: 1` so toggling them emails administrators (`a33d02d12`).

# Citations

1. `c17b42509` — Dynamic routing constraint for plugin attachments (#39862).
2. `f34f62a33` — Disable "Use current date as start date for new issues" by default for new installations (#43895).
3. `86f167674` — Revert r23811 around `Setting` table persistence (#31531).
4. `a33d02d12` — Disable webhooks by default and send security notification on change (#29664).
