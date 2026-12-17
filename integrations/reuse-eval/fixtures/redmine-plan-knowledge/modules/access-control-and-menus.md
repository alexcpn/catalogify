---
type: Module
title: Access Control, Menus, Sudo Mode, and 2FA
description: Enforces role-based permissions, renders navigation menus, and guards sensitive actions with sudo mode and 2FA.
tags: [lib, permissions, menus, security, twofa]
timestamp: 2025-08-10T13:23:14+00:00
source_files:
  - lib/redmine/access_control.rb
  - lib/redmine/menu_manager.rb
  - lib/redmine/sudo_mode.rb
  - lib/redmine/twofa.rb
generated_by: catalogify/0.10.1
open_questions:
  - "What is the exact session validity window for sudo mode before re-authentication is required, and is it configurable per deployment?"
---

# Responsibilities

`Redmine::AccessControl` maintains the global permission registry mapping permission symbols to controller/action pairs, project modules, and visibility requirements (`:public`, `:loggedin`, `:member`, `:read`). `Redmine::MenuManager` builds and filters hierarchical navigation menus (`:top_menu`, `:account_menu`, `:application_menu`, `:admin_menu`, `:project_menu`) based on the current user's permissions and `:if` predicates. `Redmine::SudoMode` intercepts sensitive controller actions to require recent password confirmation, while `Redmine::Twofa` manages pluggable two-factor authentication schemes.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::AccessControl.map` | Yields a `Mapper` to register permissions and `project_module` blocks. |
| `Redmine::AccessControl.permissions` | Returns all registered `Permission` objects. |
| `Redmine::AccessControl.allowed_actions` | Resolves controller/action keys permitted for a given permission symbol. |
| `Redmine::AccessControl.available_project_modules` | Lists module symbols toggleable per project (`EnabledModule`). |
| `Redmine::MenuManager::MenuController#current_menu_item` | Resolves the active menu item for a controller action. |
| `Redmine::MenuManager::MenuHelper#render_menu` | Renders a named menu filtered by permissions and `:if` procs. |
| `Redmine::SudoMode::ClassMethods#require_sudo_mode` | Declares controller actions that require active sudo confirmation. |
| `Redmine::Twofa.register_scheme` | Registers a 2FA scheme implementation (e.g., TOTP). |
| `Redmine::Twofa.for_user` | Returns the active 2FA handler for a given `User`. |

# Dependencies

* **Populated by**: [Preparation, Plugins, Hooks, and Themes](redmine-preparation-and-plugins.md) (`Redmine::Preparation.prepare`).
* **Included in**: [ApplicationController and Base Helpers](application-controller-and-helpers.md) (`MenuController`, `MenuHelper`, `SudoMode::Controller`).
* **Used by**: [Projects and Memberships](../apis/projects-and-memberships.md) (`Role`, `EnabledModule`), [Users, Authentication, and OAuth2](../apis/users-auth-and-oauth2.md) (`AccountController`, Doorkeeper OAuth2 scopes in `config/initializers/30-redmine.rb`).

# Gotchas

* **Plugin translation load order**: Menu items defined by plugins previously failed with `const_missing` or broken translations if loaded before localization setup (`d8c97b32d`, `792b7f30e`).
* **Admin menu SVG icons**: Menu items in the admin and project menus now support custom SVG icons via `IconsHelper` (`d8fa57755`, `794fe6a7c`).

# Citations

1. `d8c97b32d` — Fixes #780: `MenuItem::GLoc` load-order error when a plugin loads early.
2. `792b7f30e` — Fixes #649: translation and options handling for `Redmine::Plugin#menu`.
3. `d8fa57755` — Allows plugins to add custom SVG icons for menu items (#23980).
4. `794fe6a7c` — Replaces icons in administration menu with SVG icons (#23980).
