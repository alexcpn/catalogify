---
type: API Resource
title: Attachments, Documents, News, and Reactions
description: File attachments, project documents, news/comments, watchers, and emoji reactions.
tags: [attachments, documents, news, watchers, reactions]
timestamp: 2026-09-13T06:03:42+00:00
source_files:
  - app/models/attachment.rb
  - app/models/document.rb
  - app/models/news.rb
  - app/models/comment.rb
  - app/models/watcher.rb
  - app/models/reaction.rb
  - app/controllers/attachments_controller.rb
  - app/controllers/reactions_controller.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are orphaned temporary Attachment records from abandoned uploads cleaned up by a rake task or scheduled job?"
---

# Responsibilities

`Attachment` manages polymorphic file uploads (`container_type`/`container_id`), disk storage paths, MIME type detection, size/extension validation, and thumbnailing. `Document` and `News` (with `Comment`) provide project-scoped documentation and announcements. `Watcher` implements polymorphic subscriptions (`watchable`), and `Reaction` implements polymorphic reactions (`reactable`: issues, journals, news, messages) managed via `ReactionsController`.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Attachment#diskfile` | Returns the on-disk storage path for the attachment. |
| `Attachment#visible?` | Delegates visibility to the attachment's container. |
| `Attachment#increment_download` | Increments download counter atomically. |
| `Reaction.build_detail_map_for` | Preloads reaction counts and user state for a collection of reactables. |
| `AttachmentsController` | Handles upload, download, thumbnail, and deletion of attachments. |
| `ReactionsController` | Handles `create` and `destroy` for user reactions. |

# Dependencies

* **Routing**: [Routing and Settings](../operations/routing-and-settings.md) (`config/routes.rb` attachment constraints and `reactions` resource).
* **Webhooks**: [Webhooks and Notifications](webhooks-and-notifications.md) (deleting an issue attachment via AJAX triggers issue webhooks).

# Gotchas

* **Content-type detection**: Attachment content types are detected from file contents rather than trusting client-provided MIME headers (`aaa7a420c`).
* **Reactions feature toggle**: Reactions were introduced across `config/settings.yml`, `db/migrate/20250423065135_create_reactions.rb`, models, controllers, and views (`403c10091`).

# Citations

1. `aaa7a420c` — Detect attachment content type from file contents instead of trusting client-provided values (#43484).
2. `403c10091` — Introduce reactions feature to issues, notes, news, and forums (#42630).
