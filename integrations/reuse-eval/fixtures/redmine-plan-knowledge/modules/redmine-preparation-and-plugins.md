---
type: Module
title: Preparation, Plugins, Hooks, and Themes
description: Bootstraps Redmine registries, loads plugins, dispatches hooks, and manages themes.
tags: [lib, preparation, plugins, hooks, themes]
timestamp: 2026-09-14T06:26:01+00:00
source_files:
  - lib/redmine/preparation.rb
  - lib/redmine/plugin.rb
  - lib/redmine/plugin_loader.rb
  - lib/redmine/hook.rb
  - lib/redmine/themes.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are plugins expected to register permissions and menus strictly inside their init.rb, or can they hook into Redmine::Preparation.prepare on code reload?"
---

# Responsibilities

`Redmine::Preparation.prepare` is invoked from `config/initializers/30-redmine.rb` inside `Rails.application.config.to_prepare` to wire `ApplicationRecord` mixins (`Positioned`, `Mentionable`, `Webhookable`, `I18n`), register built-in SCM adapters, populate `AccessControl`, `MenuManager`, `Activity`, `Search`, and `WikiFormatting`, and register the `.rsb` API template handler. `Redmine::PluginLoader` discovers and initializes plugins from `plugins/`, `Redmine::Plugin` provides the plugin DSL and version/dependency checks, `Redmine::Hook` dispatches controller/view/model extension hooks, and `Redmine::Themes` discovers UI themes and their asset paths.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::Preparation.prepare` | Wires `ApplicationRecord` mixins, SCM adapters, permissions, menus, search, activity, and `.rsb` template handler. |
| `Redmine::Plugin.register` | Registers a plugin by ID with metadata, settings, permissions, and menus. |
| `Redmine::Plugin.all` | Returns all registered `Redmine::Plugin` instances. |
| `Redmine::Plugin#requires_redmine` | Enforces Redmine version constraints for a plugin (`PluginRequirementError` on mismatch). |
| `Redmine::PluginLoader.load` | Scans plugin directories, adds autoload paths, and runs each plugin's `init.rb`. |
| `Redmine::Hook.add_listener` | Registers a `Redmine::Hook::Listener` subclass for hook callbacks. |
| `Redmine::Hook.call_hook` | Invokes all registered listeners for a named hook and returns combined output. |
| `Redmine::Hook::Helper#call_hook` | View/controller helper delegating hook execution with view context. |

# Dependencies

* **Wired by**: [Rails Configuration and Initializers](../operations/rails-configuration-and-initializers.md) (`config/initializers/30-redmine.rb` calls `Redmine::Preparation.prepare` and `Redmine::PluginLoader.load`).
* **Populates**: [Access Control, Menus, Sudo Mode, and 2FA](access-control-and-menus.md), [Search and Activity Feeds](search-and-activity.md), [Wiki Formatting and Macros](wiki-formatting-and-macros.md), and [SCM Integration](scm-integration.md).
* **Co-change**: `lib/redmine` changes together with `config/initializers` at 4.0x lift because `to_prepare` hooks and asset path registration live in `config/initializers/30-redmine.rb`.

# Gotchas

* **Reloading in Rails console (`reload!`)**: Modifying or clearing registries without guarding against `to_prepare` re-execution caused `RuntimeError` on `reload!` in Rails console (`61e223f69`).
* **Theme asset paths**: Moving `public/` assets to `app/assets/` required preserving legacy theme asset path discovery (`0fa084852`).

# Citations

1. `61e223f69` — Fix RuntimeError on `reload!` in the Rails console (#38155).
2. `0fa084852` — Revert r22694 during asset migration (#39111).
