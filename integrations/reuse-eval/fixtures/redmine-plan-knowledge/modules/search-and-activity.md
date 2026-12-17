---
type: Module
title: Search and Activity Feeds
description: Registers searchable models and activity providers across projects and controllers.
tags: [lib, search, activity, acts]
timestamp: 2026-05-07T10:03:20+00:00
source_files:
  - lib/redmine/search.rb
  - lib/redmine/activity.rb
  - app/controllers/search_controller.rb
  - app/controllers/activities_controller.rb
generated_by: catalogify/0.10.1
open_questions:
  - "In multi-process deployments using the default memory_store for config.redmine_search_cache_store, how stale can cached search result IDs become across workers?"
---

# Responsibilities

`Redmine::Search` provides a global registry of searchable model types (`issues`, `news`, `documents`, `changesets`, `wiki_pages`, `messages`, `projects`), a `Tokenizer` for multi-word phrase queries, and a `Fetcher` that caches matching IDs per search session in `Search.cache_store`. `Redmine::Activity` registers activity event providers (`issues`, `changesets`, `news`, `documents`, `files`, `wiki_edits`, `messages`, `time_entries`) consumed by `ActivitiesController` for HTML and Atom feeds.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::Search.map` | Registers searchable provider keys. |
| `Redmine::Search.cache_store` | Returns the configured Rails cache store for search result IDs. |
| `Redmine::Search::Fetcher#results` | Loads paginated ActiveRecord results for the current search query. |
| `Redmine::Search::Tokenizer#tokens` | Splits search input into tokens including quoted multi-word phrases. |
| `Redmine::Search::Controller` | Controller concern providing `default_search_scope` for contextual quick search. |
| `Redmine::Activity.map` | Registers activity provider classes and default-enabled flags. |

# Dependencies

* **Populated by**: [Preparation, Plugins, Hooks, and Themes](redmine-preparation-and-plugins.md) (`Redmine::Preparation.prepare`).
* **Configured in**: [Rails Configuration and Initializers](../operations/rails-configuration-and-initializers.md) (`config.redmine_search_cache_store` in `config/application.rb`).
* **Included in**: [ApplicationController and Base Helpers](application-controller-and-helpers.md) (`Redmine::Search::Controller`).

# Gotchas

* **Multi-word phrase tokenization**: `Search::Tokenizer` was updated to support multiple multi-word quoted phrases in a single query (`5a96997f6`).
* **Shared cache in multi-process setups**: `config/application.rb` defaults `config.redmine_search_cache_store` to `:memory_store` (32MB); multi-worker deployments must configure a shared store so paginated search requests hit the same cached IDs.

# Citations

1. `5a96997f6` — Support multiple multi-word phrases in the search engine (#38446).
