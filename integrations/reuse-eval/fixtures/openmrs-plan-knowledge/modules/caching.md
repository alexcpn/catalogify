---
type: Module
title: Caching Layer
description: Configures Infinispan as OpenMRS Core's Spring CacheManager and provides RolePrivilegeCache for flattened role-privilege resolution.
tags:
  - caching
  - infinispan
  - jgroups
  - rbac
timestamp: 2026-07-24T11:14:02-04:00
source_files:
  - api/src/main/java/org/openmrs/api/cache/CacheConfig.java
  - api/src/main/java/org/openmrs/api/cache/RolePrivilegeCache.java
  - api/src/main/java/org/openmrs/api/cache/RolePrivileges.java
  - api/src/main/resources/cache-api.yaml
  - api/src/main/resources/infinispan-api.xml
  - api/src/main/resources/infinispan-api-local.xml
generated_by: catalogify/0.10.1
open_questions:
  - "In clustered mode (cache.type=cluster), what is the expected maximum staleness window if a role is modified directly in SQL outside UserService?"
---

# Responsibilities

`CacheConfig` provides the Spring `apiCacheManager` (`SpringEmbeddedCacheManager` backed by Infinispan), replacing Ehcache since 2.8.x to support both local (`infinispan-api-local.xml`) and clustered invalidation caches (`infinispan-api.xml` over JGroups). Modules and core declare caches in `cache-api.yaml` referencing templates such as `entity` and `role-privileges`. `RolePrivilegeCache` caches flattened, immutable `RolePrivileges` closures per role so privilege and superuser checks avoid repeatedly traversing the role inheritance graph.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `CacheConfig.apiCacheManager()` | Builds the Infinispan `SpringEmbeddedCacheManager`, configures JGroups if `cache.type=cluster`, and registers caches from `cache-api.yaml`. |
| `RolePrivilegeCache` | Spring component managing the `rolePrivileges` cache and coalescing concurrent misses per role. |
| `RolePrivilegeCache.CACHE_NAME` | Constant `"rolePrivileges"` naming the Infinispan cache. |
| `RolePrivilegeCache.setDaemonCallerKey(Daemon.CallerKey callerKey)` | Receives the `Daemon` capability token during initialization. |
| `RolePrivileges` | Immutable snapshot of a role's flattened privilege names and superuser flag. |

# Dependencies

- Uses [API Context and Daemon](../modules/api-context.md) (`Daemon`) to load fresh `Role` graphs inside a daemon thread on cache miss, avoiding authorization recursion (`Get Roles`).
- Used by [Security and Authorization](../modules/security-authorization.md) and [User Service and Context DAO](../services/user-service.md) for fast privilege/superuser checks and `@CacheEvict` invalidation on role/privilege mutations.
- Enabled by `@EnableCaching` in [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`AOPConfig`).

# Gotchas

- `RolePrivilegeCache` reads directly from `apiCacheManager` rather than using `@Cacheable` on a service method so privilege checks do not re-enter the service AOP stack (`1b5421a9a`, `#6383`).
- On a cache miss, `RolePrivilegeCache` loads a fresh `Role` in a daemon thread instead of trusting the caller's `UserContext` instance, because long-lived `UserContext` objects can hold stale detached role graphs (`1b5421a9a`).
- The `role-privileges` template in `infinispan-api.xml` sets a `lifespan` TTL (3,600,000 ms) because eviction only fires on API mutations (`@CacheEvict`) and eviction is not atomic with an in-flight daemon refresh (`1b5421a9a`).
- In clustered deployments (`cache.stack=kubernetes` / JGroups), `CacheConfig` computes `cache.api.bind.port` relative to `jgroups.bind.port` to avoid `BindException` port collisions (`ef6b6f139`).

# Key files

- `api/src/main/java/org/openmrs/api/cache/CacheConfig.java`
- `api/src/main/java/org/openmrs/api/cache/RolePrivilegeCache.java`
- `api/src/main/resources/cache-api.yaml`
- `api/src/main/resources/infinispan-api.xml`

# Citations

1. `1b5421a9a` (`#6383`) — Added `RolePrivilegeCache` to cache flattened role privileges for privilege and superuser checks.
2. `ef6b6f139` — Fixed `java.net.BindException` port range collision when using `kubernetes` as `cache.stack`.
3. `938eb4254` — Initial `CacheConfig` introduction.
