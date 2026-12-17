---
type: Module
title: ApplicationController and Base Helpers
description: Shared request lifecycle, session/API auth, localization, and core view helpers.
tags: [controllers, helpers, auth, i18n, icons]
timestamp: 2026-09-12T11:53:39+00:00
source_files:
  - app/controllers/application_controller.rb
  - app/helpers/application_helper.rb
  - app/helpers/icons_helper.rb
  - app/helpers/svg_icon_helper.rb
  - app/helpers/routes_helper.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Which controllers intentionally skip check_if_login_required or verify_authenticity_token, and how are new API-only endpoints expected to opt in?"
---

# Responsibilities

`ApplicationController` defines Redmine's global `before_action` pipeline (`api_session`, `session_expiration`, `user_setup`, `check_if_login_required`, `set_localization`, `check_password_change`, `check_twofa_activation`), CSRF handling, API key / OAuth2 / HTTP Basic authentication, and `Unauthorized` / `MissingTemplate` rescue handlers. `ApplicationHelper` provides cross-cutting view helpers (`link_to_issue`, `link_to_user`, `link_to_mention`, `format_object`, `textilizable`), while `IconsHelper`, `SvgIconHelper`, and `RoutesHelper` render SVG sprite icons and project/issue URLs.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `ApplicationController#user_setup` | Resolves `User.current` from session, autologin cookie, API key, or OAuth2 token. |
| `ApplicationController#require_login` | Redirects unauthenticated HTML requests to login or returns 401 for API requests. |
| `ApplicationController#verify_authenticity_token` | Enforces CSRF protection for non-API requests. |
| `ApplicationController#api_session` | Establishes a transient `NullSession` for API requests. |
| `ApplicationHelper#link_to_issue` | Renders a formatted link to an `Issue` with optional subject/status. |
| `ApplicationHelper#link_to_mention` | Renders `@user` mention links with visibility checks. |
| `ApplicationHelper#format_object` | Formats Redmine domain objects (`Issue`, `TimeEntry`, `User`, `CustomValue`, etc.) for display. |
| `ApplicationHelper#authorize_for` | Checks controller/action authorization for the current user and project. |

# Dependencies

* **Includes**: [Access Control, Menus, Sudo Mode, and 2FA](access-control-and-menus.md), [Search and Activity Feeds](search-and-activity.md), and [Export and Pagination](export-and-pagination.md).
* **Subclassed by**: All feature controllers in `app/controllers/`, plus Doorkeeper's `ApplicationsController`, `AuthorizationsController`, and `AuthorizedApplicationsController` (configured in `config/initializers/30-redmine.rb`).
* **Co-change**: `app/helpers` changes with `app/views` (lift 1.9) and `test/helpers` (lift 6.2).

# Gotchas

* **Null session for API requests**: API requests must use `NullSession` (`api_session` before_action) so an existing browser cookie session is not reused or mutated (`cc1fb0381`).
* **Failed API key auth must not send Basic challenge**: Sending `WWW-Authenticate: Basic` when an API key fails caused browsers/clients to pop up basic auth prompts (`eb141a724`).
* **Rails 8 `find_model_object` signature**: Rails 8 upgrade exposed an `ArgumentError` in `find_model_object` when called without arguments (`be07d4d01`).
* **Invalid custom field query params**: Malformed custom field query parameters must be rescued cleanly rather than returning 500 (`66fc9f463`).
* **N+1 in `parse_redmine_links` and `link_to_mention`**: User lookups and visibility checks in `ApplicationHelper` require memoization to avoid N+1 queries on long issue threads (`b770f1439`, `695465e82`).

# Citations

1. `cc1fb0381` — Use a null session for API requests (#44249).
2. `eb141a724` — Don't send basic authentication challenge when API key authentication fails (#44165).
3. `be07d4d01` — Fix `ArgumentError` in `ApplicationController#find_model_object` in Rails 8 (#43205, #43230).
4. `66fc9f463` — Gracefully handle invalid query parameters for custom fields (#35312).
5. `b770f1439` — Memoize user lookups in `parse_redmine_links` (#44423).
6. `695465e82` — Memoize user object visibility check in `link_to_mention` (#44423).
