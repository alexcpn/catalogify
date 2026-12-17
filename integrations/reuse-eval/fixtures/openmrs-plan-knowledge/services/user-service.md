---
type: Service
title: User Service and Context DAO
description: Manages user accounts, roles, privileges, password resets, and low-level authentication queries via UserService and ContextDAO.
tags:
  - service
  - dao
  - user
  - security
timestamp: 2026-09-21T16:28:21-04:00
source_files:
  - api/src/main/java/org/openmrs/api/UserService.java
  - api/src/main/java/org/openmrs/api/impl/UserServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/UserDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateUserDAO.java
  - api/src/main/java/org/openmrs/api/db/ContextDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateContextDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "Are there any module callers that invoke ContextDAO directly instead of going through Context or UserService?"
---

# Responsibilities

`UserService` manages `User` accounts, `Role`s, `Privilege`s, password changes/activation keys, and user-role assignments, while `ContextDAO` (`HibernateContextDAO`) handles low-level authentication (`authenticate`), Hibernate session lifecycle, and privilege queries on behalf of `Context`. `UserServiceImpl` also triggers `@CacheEvict` on the `rolePrivileges` cache when roles or privileges are saved or purged.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `UserService` | Service interface for creating, updating, retiring, and querying `User`, `Role`, and `Privilege` entities. |
| `UserServiceImpl` | Service implementation enforcing password policies, activation keys, and `rolePrivileges` cache eviction. |
| `UserDAO` / `HibernateUserDAO` | Persistence interface and Hibernate implementation for users, roles, privileges, and login credentials. |
| `ContextDAO` / `HibernateContextDAO` | Low-level DAO used by `Context` for authentication, session open/close, and privilege checks. |

# Dependencies

- Persists `User`, `Role`, and `Privilege` from [Security and Administration Model](../data/security-admin-model.md).
- Works with [Security and Authorization](../modules/security-authorization.md) (`OpenmrsDelegatingPasswordEncoder`, `DaoAuthenticationScheme`).
- Evicts [Caching Layer](../modules/caching.md) (`RolePrivilegeCache` / `rolePrivileges`) on role/privilege mutations.
- Backed by [API Context and Daemon](../modules/api-context.md) (`Context` holds `ContextDAO`).

# Gotchas

- `HibernateUserDAO` uses a thread-local guard rather than `StackWalker` to prevent recursive/unsafe internal calls (`f10e3fb9a`, `#6588`).
- Activation keys for password resets must be generated with `SecureRandom` (`4e7d48fa1`, `#5919`) and password resets must go through the service API (`f0e549155`).
- Caching `getSearchLocales()` in `UserServiceImpl` caused stale search locale behavior and had to be reverted (`e72845c86`).

# Citations

1. `f10e3fb9a` (`#6588`) — Replaced `StackWalker` with a thread-local guard in `UserDAO`.
2. `1b5421a9a` (`#6383`) — Integrated `RolePrivilegeCache` eviction with `UserServiceImpl`.
3. `4e7d48fa1` (`#5919`) — Switched user activation key generation to `SecureRandom`.
4. `e72845c86` — Reverted `getSearchLocales()` caching in `UserServiceImpl`.
