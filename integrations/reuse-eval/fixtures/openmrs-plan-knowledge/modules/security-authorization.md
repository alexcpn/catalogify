---
type: Module
title: Security and Authorization
description: Enforces @Authorized method-level privileges via AOP, resolves inherited role closures, and handles authentication and password encoding in OpenMRS Core.
tags:
  - security
  - authorization
  - authentication
  - aop
timestamp: 2026-09-21T16:28:21-04:00
source_files:
  - api/src/main/java/org/openmrs/aop/AuthorizationAdvice.java
  - api/src/main/java/org/openmrs/annotation/Authorized.java
  - api/src/main/java/org/openmrs/api/context/DaoAuthenticationScheme.java
  - api/src/main/java/org/openmrs/api/context/UsernamePasswordAuthenticationScheme.java
  - api/src/main/java/org/openmrs/spring/OpenmrsDelegatingPasswordEncoder.java
  - api/src/main/java/org/openmrs/spring/LegacyOpenmrsPasswordEncoder.java
  - api/src/main/java/org/openmrs/util/Security.java
  - api/src/main/java/org/openmrs/util/PrivilegeConstants.java
generated_by: catalogify/0.10.1
open_questions:
  - "When upgrading legacy password hashes via OpenmrsDelegatingPasswordEncoder.upgradeEncoding(), is re-encoding triggered on every login or only when a specific encoder ID is configured?"
  - "Are there any service methods in core that rely on class-level @Authorized rather than method-level annotations?"
---

# Responsibilities

The security and authorization layer enforces role-based access control (RBAC) across every Spring-managed service bean. `AuthorizationAdvice` intercepts service calls before execution, inspects `@Authorized` metadata, and verifies that the current `UserContext` holds the required privileges (or that the thread is a `Daemon` thread). Authentication and credential verification are handled by `DaoAuthenticationScheme` / `UsernamePasswordAuthenticationScheme` and `OpenmrsDelegatingPasswordEncoder` (with `LegacyOpenmrsPasswordEncoder` fallback for unprefixed legacy hashes).

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `AuthorizationAdvice.before(Method method, Object[] args, Object target)` | AOP `MethodBeforeAdvice` checking `@Authorized` privileges before every service call. |
| `@Authorized` | Annotation declaring required `value()` privileges and `requireAll()` boolean on service methods. |
| `DaoAuthenticationScheme.authenticate(Credentials credentials)` | Authenticates `UsernamePasswordCredentials` against `ContextDAO`. |
| `OpenmrsDelegatingPasswordEncoder.encode(CharSequence rawPassword)` | Encodes passwords using the configured encoder ID or falls back without prefix for legacy compatibility. |
| `OpenmrsDelegatingPasswordEncoder.matches(CharSequence rawPassword, String prefixedPassword)` | Verifies raw passwords against `{id}`-prefixed or legacy unprefixed hashes. |
| `LegacyOpenmrsPasswordEncoder` | Fallback `PasswordEncoder` supporting OpenMRS legacy SHA-512 hashing. |
| `Security.getRandomToken()` | Generates cryptographic tokens used for salts and activation keys. |
| `PrivilegeConstants` | Central constants class defining core privilege names (e.g., `GET_ROLES`, `MANAGE_USERS`). |

# Dependencies

- Uses [API Context and Daemon](../modules/api-context.md) (`Context.hasPrivilege()`, `Context.addProxyPrivilege()`, `Daemon.isDaemonThread()`).
- Registered as the highest-priority advisor (`order = 1`) by [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`AOPConfig`).
- Relies on [Caching Layer](../modules/caching.md) (`RolePrivilegeCache`) to flatten and cache inherited role privilege closures without re-entering the service AOP stack.
- Persists users, roles, privileges, and login credentials via [User Service and Context DAO](../services/user-service.md) and [Security and Administration Model](../data/security-admin-model.md).

# Gotchas

- Java does not inherit method annotations: if a subclass or interface redeclares a service method (e.g., to narrow a return type), reading `method.getAnnotation()` directly would silently drop `@Authorized`. `AuthorizationAdvice` uses `AnnotationUtils.findAnnotation()` and caches resolved `AuthorizationMetadata` per `Method` in a `ConcurrentHashMap` (`a48d5d8a3`).
- When `@Authorized` is present with an empty privilege list, it still requires the caller to be authenticated or hold proxy privileges (`AuthorizationAdvice.before`).
- `AuthorizationAdvice` temporarily adds `PrivilegeConstants.GET_ROLES` as a proxy privilege while evaluating `Context.hasPrivilege()` so privilege resolution itself does not fail authorization.
- `OpenmrsDelegatingPasswordEncoder` intentionally omits the `{id}` prefix when delegating to `LegacyOpenmrsPasswordEncoder` so existing unprefixed password hashes remain valid without breaking upgrades (`OpenmrsDelegatingPasswordEncoder`).

# Citations

1. `a48d5d8a3` (`#6508`) — Cached `@Authorized` metadata in `AuthorizationAdvice` and added class-hierarchy annotation resolution tests.
2. `f0e549155` (`#5379`, `#5384`) — Enforced that password resets must go through the service API.
3. `619549100` — Reverted premature `User.forcePasswordChange` / expiration changes touching `AuthorizationAdvice`.
