---
type: API Resource
title: Mail Handler and CSV Imports
description: Inbound email-to-issue/reply ingestion and multi-step CSV imports.
tags: [mail-handler, imports, csv, email]
timestamp: 2026-09-03T01:09:55+00:00
source_files:
  - app/models/mail_handler.rb
  - app/controllers/mail_handler_controller.rb
  - app/models/import.rb
  - app/models/issue_import.rb
  - app/controllers/imports_controller.rb
generated_by: catalogify/0.10.1
open_questions:
  - "What maximum CSV row count or file size is recommended before running IssueImport asynchronously?"
---

# Responsibilities

`MailHandler` (an `ActionMailer::Base` receiver) parses inbound RFC 2822 emails to create issues, issue journal replies, or forum message replies, enforcing sender permissions and extracting keyword attributes; `MailHandlerController` exposes an HTTP endpoint for mail-relay ingestion. `Import` (STI base for `IssueImport`, `TimeEntryImport`, `UserImport`) and `ImportsController` implement a multi-step CSV import wizard (`new` -> `settings` -> `mapping` -> `run` -> `show`) tracked via `ImportItem`.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `MailHandler.receive` | Parses a raw email and dispatches to issue, journal, or message handlers. |
| `MailHandler.safe_receive` | Wraps `receive` with error logging for rake/HTTP callers. |
| `Import#parse_file` | Reads uploaded CSV rows according to encoding/separator settings. |
| `Import#read_items` | Streams parsed rows into `ImportItem` records. |
| `ImportsController#mapping` | Configures CSV column-to-attribute mappings. |
| `ImportsController#run` | Executes item import and redirects to results (`show`). |

# Dependencies

* **Domain Targets**: [Issues and Workflows](issues-and-workflows.md), [Time Tracking and Enumerations](timelog-and-enumerations.md), [Users, Authentication, and OAuth2](users-auth-and-oauth2.md).
* **Custom Fields**: [Custom Fields and Field Formats](../modules/custom-fields-and-field-formats.md) (CSV import/export round-tripping).

# Gotchas

* **Mail reply permissions**: Adding a reply to an issue via `MailHandler` enforces the same permissions as replying through the UI (`189d23cf5`).
* **CSV CRLF & multibyte encoding**: `Import` opens CSV files in binary mode to preserve CRLF on Windows (`54af40e01`) and handles multibyte characters during encoding auto-detection (`1d46be8b0`).

# Citations

1. `189d23cf5` — Require same permissions to add a reply to an issue through mail handler as in the UI (#44118).
2. `54af40e01` — Open CSV import files in binary mode to preserve CRLF on Windows (#44051, #41434).
3. `1d46be8b0` — Fix CSV import file encoding auto-detection failure with multibyte characters (#41464).
