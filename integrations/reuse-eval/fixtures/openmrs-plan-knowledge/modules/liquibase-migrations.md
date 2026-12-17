---
type: Module
title: Liquibase Migration Engine
description: Discovers versioned Liquibase changelogs and executes schema and core-data migrations programmatically via DatabaseUpdater.
tags:
  - liquibase
  - migrations
  - database
  - startup
timestamp: 2026-06-02T13:17:10-04:00
source_files:
  - api/src/main/java/org/openmrs/util/DatabaseUpdater.java
  - api/src/main/java/org/openmrs/liquibase/LiquibaseProvider.java
  - api/src/main/java/org/openmrs/liquibase/ChangeLogDetective.java
  - api/src/main/java/org/openmrs/liquibase/ChangeLogVersionFinder.java
  - api/src/main/java/org/openmrs/liquibase/ChangeLogVersions.java
  - api/src/main/java/org/openmrs/liquibase/OpenmrsClassLoaderResourceAccessor.java
generated_by: catalogify/0.10.1
open_questions:
  - "Under what exact conditions does DatabaseUpdater skip Liquibase checks on restart when core/module versions have not changed (TRUNK-6418)?"
---

# Responsibilities

The Liquibase migration engine manages schema initialization and incremental upgrades at startup and during installation. `DatabaseUpdater` coordinates JDBC connections, checks whether unapplied changesets exist, and executes Liquibase changelogs with optional interactive `ChangeSetExecutorCallback` prompts. `ChangeLogDetective` and `ChangeLogVersionFinder` determine which versioned update files apply to an existing database, while `OpenmrsClassLoaderResourceAccessor` resolves changelogs from both core and module classloaders.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `DatabaseUpdater.executeChangelog()` | Runs pending core Liquibase update changelogs against the configured database. |
| `DatabaseUpdater.executeChangelog(String changelog, ChangeSetExecutorCallback callback)` | Executes a specific changelog file and invokes `callback` per changeset. |
| `DatabaseUpdater.updatesRequired()` | Checks whether unrun Liquibase changesets are pending. |
| `DatabaseUpdater.allowAutoUpdate()` | Returns whether `auto_update_database` runtime property permits automatic updates. |
| `DatabaseUpdater.getConnection()` | Opens a JDBC `Connection` using runtime properties. |
| `LiquibaseProvider` | Abstraction supplying configured `Liquibase` instances for testability and execution. |
| `ChangeLogDetective` | Inspects the database and changelog history to find initial/update changelog versions. |
| `ChangeLogVersionFinder` | Resolves ordered changelog version files (`1.9.x` through `3.0.x`). |

# Dependencies

- Reads changelog XML files documented in [Liquibase Changesets and Snapshots](../operations/liquibase-changesets.md).
- Invoked during web startup and upgrade flows by [Web Lifecycle and Spring MVC](../modules/web-lifecycle.md) (`Listener`) and [Web Startup, Initialization, and Update Filters](../modules/web-filters.md) (`UpdateFilter`, `DatabaseUpdaterWrapper`, `InitializationFilter`).
- Uses runtime database properties managed by [API Context and Daemon](../modules/api-context.md) (`Context.getRuntimeProperties()`).

# Gotchas

- `DatabaseUpdater` and `DatabaseDetective` must explicitly load JDBC drivers via `Class.forName()` in certain container/setup paths; removing `Class.forName()` broke database initialization and had to be reverted (`e67987710`, `#3813`).
- `DatabaseUpdater` previously suffered from lazy static initialization race conditions (`c842d0a1d`).
- To avoid slow startups on every restart, Liquibase checks and data imports were gated on core/module version changes (`f7708fe72`, `#5603`) and JAR expansion on every restart was eliminated (`9ecb855fa`).

# Citations

1. `e67987710` (`#3813`) — Reverted removal of `Class.forName()` for loading JDBC drivers in `DatabaseUpdater` and `InitializationFilter`.
2. `f7708fe72` (`#5603`) — Run Liquibase checks and data imports only when core or module versions change.
3. `9ecb855fa` — Avoid expanding JARs on every restart.
4. `c842d0a1d` — Eradicated lazy static initialization race conditions in `DatabaseUpdater`.
5. `949b8a177` (`#6150`) — Fixed initial setup with MariaDB driver.
