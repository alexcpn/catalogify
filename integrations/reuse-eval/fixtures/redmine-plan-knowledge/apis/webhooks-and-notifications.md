---
type: API Resource
title: Webhooks and Notifications
description: Event-driven HTTP webhooks with SSRF protection, HMAC signing, and ActionMailer notifications.
tags: [webhooks, notifications, mailer, activejob, security]
timestamp: 2026-09-14T21:09:55+00:00
source_files:
  - app/models/webhook.rb
  - app/models/webhook_payload.rb
  - app/jobs/webhook_job.rb
  - app/controllers/webhooks_controller.rb
  - app/models/mailer.rb
  - lib/redmine/notifiable.rb
generated_by: catalogify/0.10.1
open_questions:
  - "What retry/backoff policy does ActiveJob apply when WebhookJob encounters transient 5xx responses or SocketError?"
---

# Responsibilities

`Webhook` stores user-owned webhook subscriptions scoped to projects and event names (`issue`, `time_entry`, `news`, `wiki_page`, `version`, etc. via `acts_as_webhookable`). When a subscribed event fires, `Webhook.trigger` enqueues `WebhookJob`, which runs under `hook.user` (verifying `user.active?` and object visibility) and delegates HTTP POST delivery to `Webhook::Executor` with optional `X-Redmine-Signature-256` HMAC-SHA256 signing. `WebhooksController` provides sudo-protected CRUD gated by `Setting.webhooks_enabled?` and `:use_webhooks`. `Mailer` and `Redmine::Notifiable` handle email and security notifications.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Webhook.enabled?` | Checks `Setting.webhooks_enabled?`. |
| `Webhook.trigger` | Finds matching hooks for an event/object and enqueues `WebhookJob`. |
| `Webhook#editable?` | Checks whether a user can edit/delete the webhook. |
| `Webhook::Executor#call` | Validates resolved IPs, opens `Net::HTTP` directly to each IP, and POSTs signed JSON payload. |
| `WebhookJob#perform` | Executes webhook delivery in the background as `hook.user`. |
| `WebhooksController` | Manages user/admin webhook CRUD with `require_sudo_mode :create, :update, :destroy`. |
| `Redmine::Notifiable.all` | Lists all email notification event types configurable by users/admins. |

# Dependencies

* **Schema & Settings**: [Database Schema and Migrations](../data/database-schema-and-migrations.md) (`create_webhooks`), [Routing and Settings](../operations/routing-and-settings.md) (`webhooks_enabled` default `0` with `security_notifications: 1`).
* **Permissions & Sudo**: [Access Control, Menus, Sudo Mode, and 2FA](../modules/access-control-and-menus.md) (`:use_webhooks`, `require_sudo_mode`).
* **Event Sources**: [Issues and Workflows](issues-and-workflows.md), [Time Tracking and Enumerations](timelog-and-enumerations.md).

# Gotchas

* **SSRF & redirect blocking**: `Webhook::Executor` uses `Net::HTTP` directly with `WebhookEndpointValidator.ips_for_uri` to validate target IPs (`3629315f3`) and never follows HTTP redirects (`3a096092e`).
* **Disabled by default + security alert**: Webhooks are disabled by default (`Setting.webhooks_enabled == 0`) and toggling the setting triggers a `Mailer` security notification (see [Routing and Settings](../operations/routing-and-settings.md)).
* **Nil user guard & safe attributes**: `Webhook#editable?` guards against `nil` user (`0b49b8fd9`), and parameters/secrets are filtered through `Redmine::SafeAttributes` (`7e3a3b0f8`).

# Citations

1. `d90d192f4` — Introduces issue webhooks with ActiveJob and HMAC signing (#29664).
2. `3629315f3` — Use `net/http` for webhooks and strictly validate target IP addresses (#44143, #29664).
3. `3a096092e` — Webhooks should not follow redirects (#43905, #29664).
4. `0b49b8fd9` — Guard `Webhook#editable?` against nil user (#44337).
5. `7e3a3b0f8` — Use `safe_attributes` for Webhook parameters and secret handling (#44337).
