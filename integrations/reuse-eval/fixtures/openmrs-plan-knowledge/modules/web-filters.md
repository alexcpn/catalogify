---
type: Module
title: Web Startup, Initialization, and Update Filters
description: Intercepts incoming HTTP requests during first-time setup, database schema updates, or startup failures using Velocity-rendered wizard flows.
tags:
  - web
  - filters
  - initialization
  - liquibase
timestamp: 2026-09-25T18:26:05+00:00
source_files:
  - web/src/main/java/org/openmrs/web/filter/StartupFilter.java
  - web/src/main/java/org/openmrs/web/filter/initialization/InitializationFilter.java
  - web/src/main/java/org/openmrs/web/filter/initialization/DatabaseDetective.java
  - web/src/main/java/org/openmrs/web/filter/update/UpdateFilter.java
  - web/src/main/java/org/openmrs/web/filter/update/DatabaseUpdaterWrapper.java
  - web/src/main/java/org/openmrs/web/filter/startuperror/StartupErrorFilter.java
generated_by: catalogify/0.10.1
open_questions:
  - "In UpdateFilter, how is concurrent access handled if two admin sessions attempt to trigger database updates simultaneously?"
---

# Responsibilities

`StartupFilter` is the base servlet filter shared by three lifecycle gates that intercept requests before normal application traffic runs: `InitializationFilter` (runs the first-time setup wizard when no runtime properties exist), `UpdateFilter` (prompts an authenticated superuser to apply pending Liquibase updates when `auto_update_database` is false), and `StartupErrorFilter` (renders fatal startup errors such as missing mandatory modules). Each filter renders Velocity (`.vm`) templates and executes background `WizardTask`s when needed.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `StartupFilter` | Abstract base filter handling Velocity template rendering and wizard step routing. |
| `InitializationFilter` | Guides database creation, runtime properties generation, and initial admin user setup. |
| `DatabaseDetective` | Detects database engine/driver and connectivity during the initialization wizard. |
| `UpdateFilter` | Checks for pending Liquibase changesets and runs `DatabaseUpdaterWrapper` when confirmed. |
| `DatabaseUpdaterWrapper` | Wraps `DatabaseUpdater` calls for `UpdateFilter` progress reporting. |
| `StartupErrorFilter` | Displays startup exceptions (`Listener.getErrorAtStartup()`) instead of serving a broken app. |

# Dependencies

- Reads startup state flags from [Web Lifecycle and Spring MVC](../modules/web-lifecycle.md) (`Listener.runtimePropertiesFound()`, `Listener.isSetupNeeded()`, `Listener.errorOccurredAtStartup()`).
- Delegates schema updates and driver loading to [Liquibase Migration Engine](../modules/liquibase-migrations.md) (`DatabaseUpdater`).
- Authenticates superusers against the database during `UpdateFilter` using [Security and Authorization](../modules/security-authorization.md) (`OpenmrsDelegatingPasswordEncoder`).

# Gotchas

- `UpdateFilter` and `InitializationFilter` previously performed expensive checks on every HTTP request even after startup completed; `f39e8f277` (`#6434`) made their skip checks cheap once the application is started.
- `UpdateFilter` holds authentication state per HTTP session (`b13fb5e02`, `#6329`) and delegates password verification through Spring's `PasswordEncoder` interfaces (`ac1bd8778`, `#6219`).
- `DatabaseDetective` and `InitializationFilter` require `Class.forName()` for JDBC driver loading during setup (`e67987710`, `#3813`).

# Citations

1. `f39e8f277` (`#6434`) — Made `UpdateFilter` and `InitializationFilter` skip checks cheap after startup.
2. `ac1bd8778` (`#6219`) — Updated `UpdateFilter` password hashing to use Spring `PasswordEncoder` interfaces.
3. `b13fb5e02` (`#6329`) — Held `UpdateFilter` authentication state per HTTP session.
4. `e67987710` (`#3813`) — Restored `Class.forName()` JDBC driver loading in `DatabaseDetective` and `InitializationFilter`.
5. `8885088e2` (`#5019`) — Removed legacy core-modules handling from `StartupErrorFilter`.
