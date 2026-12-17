---
type: Module
title: Wiki Formatting and Macros
description: Pluggable Textile/CommonMark markup rendering, syntax highlighting, and wiki page storage.
tags: [lib, wiki, formatting, markdown, textile]
timestamp: 2026-02-22T03:02:22+00:00
source_files:
  - lib/redmine/wiki_formatting.rb
  - lib/redmine/syntax_highlighting.rb
  - app/models/wiki.rb
  - app/models/wiki_page.rb
  - app/models/wiki_content.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are there any remaining Textile-only macro assumptions when rendering legacy wiki content under CommonMark?"
---

# Responsibilities

`Redmine::WikiFormatting` registers markup formatters (`:textile` and `:common_mark`), HTML parsers, and view helpers, converting user-authored text across issues, journals, news, and wiki pages into sanitized HTML via `to_html` and caching rendered output. `Redmine::SyntaxHighlighting` highlights code blocks, while `Wiki`, `WikiPage`, and `WikiContent` persist versioned project wiki pages and redirects.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::WikiFormatting.map` | Registers wiki formatter adapters (`:textile`, `:common_mark`). |
| `Redmine::WikiFormatting.to_html` | Renders markup for a format name into HTML. |
| `Redmine::WikiFormatting.formatter_for` | Returns the formatter class for the active format (or `NullFormatter`). |
| `Redmine::WikiFormatting.supports_section_edit?` | Reports whether the formatter supports partial section editing. |
| `Redmine::WikiFormatting.cache_key_for` | Builds cache keys for rendered formatted text. |

# Dependencies

* **Populated by**: [Preparation, Plugins, Hooks, and Themes](redmine-preparation-and-plugins.md) (`Redmine::Preparation.prepare`).
* **Used by**: [ApplicationController and Base Helpers](application-controller-and-helpers.md) (`ApplicationHelper#textilizable` and Redmine link parsing), [Issues and Workflows](../apis/issues-and-workflows.md), and [Webhooks and Notifications](../apis/webhooks-and-notifications.md) (`WikiPage` webhookable concern).

# Gotchas

* **HTML scrubbing vs. helper parsing**: Hi-res image and inline attachment rewriting was moved from `ApplicationHelper` into dedicated scrubbers so formatting sanitization and post-processing stay consistent (`8bf7f0911`).
* **Digest API compatibility**: Cache key generation uses `ActiveSupport::Digest` rather than direct `Digest::MD5`/`SHA1` calls (`b4bfb6b58`).

# Citations

1. `8bf7f0911` — Refactors `parse_hires_images` and `parse_inline_attachments` from `ApplicationHelper` to scrubbers (#43745).
2. `b4bfb6b58` — Replaces `Digest::MD5` / `Digest::SHA1` with `ActiveSupport::Digest` (#35217).
