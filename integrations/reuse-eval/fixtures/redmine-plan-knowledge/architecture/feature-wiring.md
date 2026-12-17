---
type: Reference
title: Feature Wiring Across Layers
description: End-to-end guide showing how a Redmine feature is wired across db/migrate/, app/, lib/redmine/, and config/.
tags: [architecture, wiring, rails, conventions]
timestamp: 2026-09-14T21:09:55+00:00
source_files:
  - lib/redmine/preparation.rb
  - config/routes.rb
  - app/controllers/webhooks_controller.rb
  - app/models/webhook.rb
generated_by: catalogify/0.10.1
---

# How a Feature Is Wired in Redmine

Adding or modifying a feature in Redmine touches a consistent stack across `db/migrate/`, `app/`, `lib/redmine/`, and `config/`. Recent features such as Webhooks (`d90d192f4`, `65a97469b`) and Reactions (`403c10091`) follow this exact pattern:

1. **Schema (`db/migrate/`)**:
   Add tables or columns in a timestamped ActiveRecord migration (e.g., `db/migrate/20251007073256_create_webhooks.rb`). When changing a default in `config/settings.yml`, Redmine also adds a migration to persist the prior default in the `settings` table so existing installations keep their behavior.

2. **Model (`app/models/`) & Mixins (`lib/redmine/acts/`)**:
   * Inherit from `ApplicationRecord` (which already includes `Redmine::Acts::Positioned`, `Redmine::Acts::Mentionable`, `Redmine::Acts::Webhookable`, and `Redmine::I18n` via `Redmine::Preparation.prepare`).
   * Include `Redmine::SafeAttributes` for mass-assignment control rather than relying solely on controller strong parameters (`7e3a3b0f8`).
   * Implement `visible?` / `self.visible_condition(user)` for row-level authorization, and attach domain behaviors (`acts_as_searchable`, `acts_as_activity_provider`, `acts_as_webhookable`).

3. **Framework Registration (`lib/redmine/preparation.rb`)**:
   * **Permissions**: Register capabilities in `Redmine::AccessControl.map` (either global/project-level or inside `map.project_module :module_name`). Each permission maps controller/action pairs (e.g., `map.permission :use_webhooks, {}, :require => :member`).
   * **Menus**: Push navigation entries into `Redmine::MenuManager.map` (`:top_menu`, `:account_menu`, `:application_menu`, `:admin_menu`, `:project_menu`).
   * **Search & Activity**: Register searchable/activity models in `Search.map` and `Activity.map`.

4. **Configuration & Routing (`config/`)**:
   * Declare feature toggles and defaults in `config/settings.yml` (accessible via `Setting.<name>` / `Setting.<name>?`, with optional `security_notifications: 1` for admin alerts).
   * Add HTTP endpoints in `config/routes.rb` (RESTful `resources` or scoped under `projects/:project_id/...`).

5. **Controller (`app/controllers/`)**:
   * Subclass `ApplicationController`, which runs `api_session`, `session_expiration`, `user_setup`, `check_if_login_required`, `set_localization`, `check_password_change`, and `check_twofa_activation` before every action.
   * Use `before_action :authorize` (or `authorize_global` / custom `User.current.allowed_to?` checks), `accept_api_auth` for REST API endpoints, and `require_sudo_mode` for sensitive mutations (`WebhooksController` uses `require_sudo_mode :create, :update, :destroy`).
   * Assign user input via `@model.safe_attributes = params[:model]`.

6. **Helpers & Views (`app/helpers/`, `app/views/`)**:
   * Because `config.action_controller.include_all_helpers = false` (`config/application.rb`), put feature-specific view helpers in `app/helpers/<feature>_helper.rb` and shared UI helpers (links, icons, formatting) in `ApplicationHelper` / `IconsHelper`.
   * Render ERB templates (`index.html.erb`, `_form.html.erb`, etc.) and `.api.rsb` templates for JSON/XML API responses.
   * Expose plugin extension points via `call_hook` (`Redmine::Hook::Helper`) in views and controllers.

7. **Background Jobs (`app/jobs/`)**:
   * Offload external HTTP calls or slow cascading deletes to `ApplicationJob` subclasses (e.g., `WebhookJob`, `DestroyProjectJob`).

# Cross-References

* [Redmine Preparation and Plugins](../modules/redmine-preparation-and-plugins.md)
* [Access Control and Menus](../modules/access-control-and-menus.md)
* [Webhooks and Notifications](../apis/webhooks-and-notifications.md)
* [Routing and Settings](../operations/routing-and-settings.md)

# Citations

1. `d90d192f4` — Introduces issue webhooks across migrations, models, controllers, jobs, and routes (#29664).
2. `65a97469b` — Adds administration webhooks listing and routes (#44337).
3. `7e3a3b0f8` — Uses `safe_attributes` for Webhook parameters and secret handling (#44337).
4. `403c10091` — Introduces reactions feature across settings, migrations, models, controllers, and views (#42630).
