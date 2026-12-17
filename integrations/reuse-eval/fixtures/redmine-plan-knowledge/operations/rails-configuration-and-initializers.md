---
type: Configuration
title: Rails Configuration and Initializers
description: Rails boot sequence, autoloading, ActiveRecord/I18n settings, and Redmine initializers.
tags: [config, rails, initializers, doorkeeper, zeitwerk]
timestamp: 2026-09-12T06:10:31+00:00
source_files:
  - config/application.rb
  - config/boot.rb
  - config/environment.rb
  - config/initializers/00-core_plugins.rb
  - config/initializers/10-patches.rb
  - config/initializers/20-mime_types.rb
  - config/initializers/30-redmine.rb
  - config/initializers/doorkeeper.rb
  - config/initializers/zeitwerk.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Which patches in config/initializers/10-patches.rb are workarounds for specific Rails/gem versions and can be retired on Rails 8?"
---

# Responsibilities

`config/application.rb` configures `RedmineApp::Application` (autoloading `lib/`, disabling `include_all_helpers`, setting `default_timezone = :local`, `yaml_column_permitted_classes`, `filter_parameters`, `cookie_store`, and `redmine_search_cache_store`). Ordered initializers (`00-core_plugins.rb` through `30-redmine.rb`, plus `doorkeeper.rb` and `zeitwerk.rb`) apply core patches, register MIME types, invoke `Redmine::Preparation.prepare` on `to_prepare`, load plugins (`Redmine::PluginLoader.load`), configure Doorkeeper OAuth2 flows/scopes/sudo mode, and register Propshaft asset paths for core, plugins, and themes.

# Key Configuration Shape

* `config.autoload_lib(ignore: %w(tasks generators plugins))` — autoloads `lib/redmine/` via Zeitwerk.
* `config.action_controller.include_all_helpers = false` — isolates helpers per controller.
* `config.filter_parameters += [:password, :salt, :twofa_totp_key, /\Akey\z/]` — scrubs sensitive parameters from logs.
* `config/initializers/30-redmine.rb` — sets `secret_token` from `Redmine::Configuration['secret_token']`, configures Doorkeeper (`authorization_code` grant, BCrypt application secrets, hashed tokens, `Redmine::AccessControl` scopes), and applies `require_sudo_mode` to Doorkeeper controllers.

# Dependencies

* **Bootstraps**: [Preparation, Plugins, Hooks, and Themes](../modules/redmine-preparation-and-plugins.md), [Users, Authentication, and OAuth2](../apis/users-auth-and-oauth2.md).
* **Co-change**: `config/initializers` changes with `lib/redmine` at 4.0x lift and `app/models` at 2.6x lift.

# Gotchas

* **Asset pipeline migration**: Moving assets from `public/` to `app/assets/` required `Redmine::AssetPath` and preserving `redmine_extension_paths` for plugins and themes in `30-redmine.rb` (`34f1c52e2`, `88519264c`).
* **ActiveSupport::Deprecation removal**: Rails 8 compatibility required replacing removed `ActiveSupport::Deprecation.warn` calls with custom deprecators (`9d5007527`).

# Citations

1. `34f1c52e2` — Move public assets to `app/assets` (#39111).
2. `88519264c` — Adds asset path to default to support old style theme (#39111).
3. `9d5007527` — Replaces removed `ActiveSupport::Deprecation.warn` with custom deprecators (#41141, #36320).
