---
type: Module
title: API Context and Daemon
description: Provides the static Context service locator, ServiceContext registry, thread-local UserContext, and Daemon privileged execution for OpenMRS Core.
tags:
  - api
  - context
  - daemon
  - service-locator
timestamp: 2026-07-24T11:14:02-04:00
source_files:
  - api/src/main/java/org/openmrs/api/context/Context.java
  - api/src/main/java/org/openmrs/api/context/ServiceContext.java
  - api/src/main/java/org/openmrs/api/context/UserContext.java
  - api/src/main/java/org/openmrs/api/context/Daemon.java
generated_by: catalogify/0.10.1
open_questions:
  - "Are there any remaining non-Spring callers of Context.setContext() or Context.setDAO() outside tests and module startup?"
  - "Which thread pools or async executors in core or modules must propagate or clear UserContext to avoid leaking authenticated sessions across requests?"
---

# Responsibilities

`Context`, `ServiceContext`, `UserContext`, and `Daemon` form the central runtime backbone of the `api/` module. `Context` exposes static accessors to core Spring-managed services (backed by the `ServiceContext` singleton) and binds a `UserContext` to the current thread via `ThreadLocal` for authentication, locale, and proxy privileges. `Daemon` runs privileged background tasks, module startup, and internal system operations on dedicated daemon threads that bypass service-layer authorization checks.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Context.getUserContext()` | Returns the thread-local `UserContext`; throws if no session is open. |
| `Context.authenticate(String username, String password)` | Authenticates credentials through the configured `AuthenticationScheme`. |
| `Context.openSession()` | Opens a Hibernate/API session on the current thread. |
| `Context.closeSession()` | Closes the current thread's session and cleans up thread-local state. |
| `Context.addProxyPrivilege(String privilege)` | Temporarily grants a privilege to the current `UserContext` for internal operations. |
| `Context.getConceptService()` / `getPatientService()` / `getUserService()` | Static service locators delegating to `ServiceContext`. |
| `ServiceContext.getInstance()` | Singleton registry holding references to all core `OpenmrsService` beans. |
| `Daemon.runInNewDaemonThread(Callable<T> callable)` | Executes a `Callable` in a daemon thread with `Daemon.isDaemonThread() == true`. |
| `Daemon.runInDaemonThread(Callable<T> callable, DaemonToken token)` | Runs module-initiated work in a daemon thread gated by `DaemonToken`. |
| `Daemon.isDaemonThread()` | Returns `true` when the current thread is a `DaemonThread`, skipping `AuthorizationAdvice`. |

# Dependencies

- Delegates persistence of user authentication and session-level queries to [User Service and Context DAO](../services/user-service.md) (`ContextDAO`).
- Works with [Security and Authorization](../modules/security-authorization.md): `AuthorizationAdvice` checks `Daemon.isDaemonThread()` and `Context.hasPrivilege()`, and `Context.authenticate()` delegates to `AuthenticationScheme` (`DaoAuthenticationScheme`).
- Uses [Caching Layer](../modules/caching.md) (`RolePrivilegeCache`) via `UserContext` / `User` role privilege resolution; `Daemon` issues a `CallerKey` capability token to `RolePrivilegeCache` during initialization.
- Wired by [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`applicationContext-service.xml`).
- Web requests open/close sessions and bind `UserContext` via [Web Lifecycle and Spring MVC](../modules/web-lifecycle.md) (`OpenmrsFilter`, `Listener`).

# Gotchas

- `Context.getUserContext()` throws an error if a session is not open on the current thread, preventing memory leaks and unclosed JDBC statements; callers outside a web request must call `Context.openSession()`/`Context.closeSession()` or run via `Daemon`.
- `ServiceContext` and `Context` lazy-static initialization historically suffered from race conditions (`c842d0a1d`); `Daemon` now exposes `Daemon.ensureInitialized()` and issues a `CallerKey` to `RolePrivilegeCache` (`1b5421a9a`, `#6383`).
- `Daemon` threads bypass `AuthorizationAdvice` entirely, so callers outside `api/` must hold a `DaemonToken` or `Daemon.CallerKey` rather than exposing unguarded daemon execution.

# Key files

- `api/src/main/java/org/openmrs/api/context/Context.java`
- `api/src/main/java/org/openmrs/api/context/ServiceContext.java`
- `api/src/main/java/org/openmrs/api/context/UserContext.java`
- `api/src/main/java/org/openmrs/api/context/Daemon.java`

# Citations

1. `1b5421a9a` (`#6383`) — Integrated `Daemon.CallerKey` and `UserContext` with `RolePrivilegeCache` for flattened role privilege checks.
2. `c842d0a1d` — Eradicated race conditions on lazy static initializations in `ServiceContext`.
3. `c4aca3af4` (`#6233`) — Updated `Context` and `UserContext` authentication/session handling.
