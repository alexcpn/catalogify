---
type: Reference
title: Architecture Overview
description: High-level architecture of the Redmine Rails monolith and how its layers connect.
tags: [architecture, overview, rails, redmine]
timestamp: 2026-09-14T06:26:01+00:00
source_files:
  - config/application.rb
  - config/routes.rb
  - lib/redmine/preparation.rb
  - app/controllers/application_controller.rb
generated_by: catalogify/0.10.1
---

# System Purpose

Redmine is a Ruby on Rails project management and issue-tracking monolith. A single Rails application (`RedmineApp::Application`) serves both HTML views (ERB templates with Propshaft/importmap assets) and REST/Atom APIs (`api.rsb` via `Redmine::Views::ApiTemplateHandler`), backed by a relational database (PostgreSQL, MySQL, or SQLite3).

# Layer Architecture

```
config/routes.rb ──▶ app/controllers/* ──▶ app/models/* ──▶ db/migrate/*
                          │                    │
                          ▼                    ▼
                    app/helpers/*        lib/redmine/*
                          │              (AccessControl, MenuManager,
                          ▼               FieldFormat, Preparation,
                    app/views/*           Search, Activity, Hook, Acts)
```

* **`config/`**: Boots Rails (`config/application.rb`), loads initializers (`config/initializers/30-redmine.rb`), defines HTTP routes (`config/routes.rb`), and declares setting defaults (`config/settings.yml`).
* **`lib/redmine/`**: Houses Redmine's framework layer—permissions (`AccessControl`), menus (`MenuManager`), plugin registry (`Plugin`, `PluginLoader`), view/controller hooks (`Hook`), custom field formats (`FieldFormat`), search/activity registries (`Search`, `Activity`), and ActiveRecord `Acts` mixins (`Positioned`, `Mentionable`, `Webhookable`, `Searchable`, `ActivityProvider`). `Redmine::Preparation.prepare` wires these registries at boot and on code reload.
* **`app/models/`**: ActiveRecord models (`ApplicationRecord` subclasses) encapsulating domain rules, `Redmine::SafeAttributes`, visibility scopes (`visible_condition`), and `acts_as_*` mixins.
* **`app/controllers/`**: `ApplicationController` subclasses handling session/API auth, authorization (`authorize`), `MenuManager::MenuController`, sudo mode (`Redmine::SudoMode::Controller`), and HTML/JSON/XML/PDF/CSV responses.
* **`app/helpers/` & `app/views/`**: View helpers (`ApplicationHelper`, resource helpers) and ERB/JS/RSB templates. Note `config.action_controller.include_all_helpers = false` in `config/application.rb`, so controllers only see their matching helper plus `ApplicationHelper` (and explicitly included helpers).
* **`app/jobs/`**: ActiveJob workers (`ApplicationJob` subclasses) for asynchronous project deletion and webhook delivery.
* **`db/migrate/`**: 328 ActiveRecord migrations evolving the schema across PostgreSQL, MySQL, and SQLite.

# Concept Map

* **How features connect**: [Feature Wiring Across Layers](feature-wiring.md)
* **Framework (`lib/redmine/` & base layers)**:
  * [Preparation, Plugins, Hooks, and Themes](../modules/redmine-preparation-and-plugins.md)
  * [Access Control, Menus, Sudo Mode, and 2FA](../modules/access-control-and-menus.md)
  * [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md)
  * [Search and Activity Feeds](../modules/search-and-activity.md)
  * [Wiki Formatting and Macros](../modules/wiki-formatting-and-macros.md)
  * [SCM Integration](../modules/scm-integration.md)
  * [Export and Pagination](../modules/export-and-pagination.md)
  * [ApplicationController and Base Helpers](../modules/application-controller-and-helpers.md)
* **Domain Verticals (`app/`)**:
  * [Issues and Workflows](../apis/issues-and-workflows.md)
  * [Projects and Memberships](../apis/projects-and-memberships.md)
  * [Queries and Reports](../apis/queries-and-reports.md)
  * [Time Tracking and Enumerations](../apis/timelog-and-enumerations.md)
  * [Webhooks and Notifications](../apis/webhooks-and-notifications.md)
  * [Users, Authentication, and OAuth2](../apis/users-auth-and-oauth2.md)
  * [Attachments, Documents, News, and Reactions](../apis/attachments-documents-and-news.md)
  * [Mail Handler and CSV Imports](../apis/mail-handler-and-imports.md)
* **Data & Operations**:
  * [Database Schema and Migrations](../data/database-schema-and-migrations.md)
  * [Core Domain Models](../data/core-domain-models.md)
  * [Rails Configuration and Initializers](../operations/rails-configuration-and-initializers.md)
  * [Routing and Settings](../operations/routing-and-settings.md)
  * [CI Pipelines](../operations/ci-pipelines.md)
