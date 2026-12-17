---
type: Module
title: Custom Fields and Field Formats
description: Extensible custom field types, casting/validation, and UI rendering across Redmine models.
tags: [lib, custom-fields, field-format, models]
timestamp: 2026-09-09T07:47:24+00:00
source_files:
  - lib/redmine/field_format.rb
  - app/models/custom_field.rb
  - app/models/custom_value.rb
  - app/models/custom_field_value.rb
  - app/controllers/custom_fields_controller.rb
  - app/helpers/custom_fields_helper.rb
generated_by: catalogify/0.10.1
open_questions:
  - "How should plugins safely register new FieldFormat::Base subclasses so they survive Rails reload! in development?"
---

# Responsibilities

`Redmine::FieldFormat` provides a registry of field format classes (`Base` subclasses such as string, int, date, list, user, version, progressbar, attachment) that handle value casting, validation, query filtering, and form/display rendering. `CustomField` (STI hierarchy including `IssueCustomField`, `ProjectCustomField`, `UserCustomField`, `TimeEntryCustomField`, etc.) stores field definitions, while `CustomValue` persists values and `CustomFieldValue` acts as the in-memory form/validation wrapper. `CustomFieldsController` and `CustomFieldsHelper` manage admin CRUD and dynamic format options.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::FieldFormat.add` | Registers a `FieldFormat::Base` subclass under a format name. |
| `Redmine::FieldFormat.find` | Looks up a format instance by name. |
| `Redmine::FieldFormat.formats_for_custom_field_class` | Returns formats permitted for a given `CustomField` STI subclass. |
| `Redmine::FieldFormat::Base#cast_value` | Casts stored string values into typed Ruby objects. |
| `CustomField#format` | Returns the `FieldFormat::Base` instance for this custom field. |
| `CustomField#query_filter_options` | Generates `Query` filter metadata for the custom field. |
| `CustomField#validate_custom_field` | Validates field configuration (regex, possible values, date offsets). |

# Dependencies

* **Initialized in**: [Rails Configuration and Initializers](../operations/rails-configuration-and-initializers.md) (`config/initializers/30-redmine.rb` resets `RecordList` target classes on `to_prepare`).
* **Used by**: [Issues and Workflows](../apis/issues-and-workflows.md), [Queries and Reports](../apis/queries-and-reports.md), [Time Tracking and Enumerations](../apis/timelog-and-enumerations.md), and [Users, Authentication, and OAuth2](../apis/users-auth-and-oauth2.md).
* **Schema**: [Database Schema and Migrations](../data/database-schema-and-migrations.md) (orphan workflow permissions cleanup when deleting issue custom fields).

# Gotchas

* **Invalid regex in custom field definition**: Saving a `CustomField` with a malformed regular expression previously triggered a 500 error before validation was hardened (`1b0307b02`).
* **CSV export vs. display formatting**: Progress bar custom fields must omit the `%` suffix in CSV export so re-importing via `IssueImport` does not fail (`4b42d6884`).
* **Multi-value user fields**: The `<< me >>` shortcut must be suppressed when a user-format custom field has multiple values enabled (`8de368193`).

# Citations

1. `1b0307b02` — Fix 500 error when saving a custom field with an invalid regular expression (#43521).
2. `4b42d6884` — Avoid adding "%" suffix in CSV export for Progress Bar custom fields (#42335, #42706).
3. `8de368193` — Do not show `<< me >>` option in user format custom fields with multiple values (#44376).
