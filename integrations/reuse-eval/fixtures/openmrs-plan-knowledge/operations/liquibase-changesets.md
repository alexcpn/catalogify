---
type: Configuration
title: Liquibase Changesets and Snapshots
description: Organizes OpenMRS Core Liquibase schema-only and core-data snapshots alongside versioned update changelogs from 1.9.x through 3.0.x.
tags:
  - liquibase
  - schema
  - migrations
  - sql
timestamp: 2026-06-02T13:17:10-04:00
source_files:
  - api/src/main/resources/liquibase-core-data.xml
  - api/src/main/resources/liquibase-schema-only.xml
  - api/src/main/resources/liquibase-update-to-latest.xml
  - api/src/main/resources/liquibase-update-to-latest-from-1.9.x.xml
  - api/src/main/resources/org/openmrs/liquibase/updates/liquibase-update-to-latest-3.0.x.xml
  - liquibase/README.md
  - liquibase/pom.xml
generated_by: catalogify/0.10.1
open_questions:
  - "When cutting a new minor release (e.g., 3.1.x), what is the exact process for rolling a new snapshot under api/src/main/resources/org/openmrs/liquibase/snapshots/?"
---

# Overview

OpenMRS Core separates fresh database creation from incremental upgrades using Liquibase XML changelogs. Top-level wrapper files in `api/src/main/resources/` delegate to versioned snapshots and update changelogs under `api/src/main/resources/org/openmrs/liquibase/`, while the `liquibase/` Maven module provides tooling and documentation for generating and validating snapshots.

# Changelog Layout

| File / Directory | Purpose |
| --- | --- |
| `api/src/main/resources/liquibase-schema-only.xml` | Backward-compatible entrypoint for initializing an empty OpenMRS schema from the latest snapshot. |
| `api/src/main/resources/liquibase-core-data.xml` | Loads required initial core metadata (roles, privileges, encounter types, global properties). |
| `api/src/main/resources/liquibase-update-to-latest.xml` | Delegates to `org/openmrs/liquibase/updates/liquibase-update-to-latest-3.0.x.xml` for incremental upgrades. |
| `api/src/main/resources/liquibase-update-to-latest-from-1.9.x.xml` | Upgrade chain from legacy 1.9.x schemas through intermediate versions to current. |
| `api/src/main/resources/org/openmrs/liquibase/updates/` | Version-specific incremental update changelogs (`1.9.x` through `3.0.x`). |
| `api/src/main/resources/org/openmrs/liquibase/snapshots/` | `core-data` and `schema-only` baseline snapshots. |
| `liquibase/README.md` | Documents snapshot generation and Liquibase maintenance workflows. |

# Dependencies

- Executed at runtime by [Liquibase Migration Engine](../modules/liquibase-migrations.md) (`DatabaseUpdater`, `ChangeLogDetective`, `ChangeLogVersionFinder`).
- Triggered on web startup or upgrade by [Web Startup, Initialization, and Update Filters](../modules/web-filters.md) (`InitializationFilter`, `UpdateFilter`).
