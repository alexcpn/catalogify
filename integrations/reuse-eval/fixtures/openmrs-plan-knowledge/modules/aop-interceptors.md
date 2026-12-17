---
type: Module
title: AOP Advice and Hibernate Interceptors
description: Configures Spring AOP advisors (authorization, logging, required data, caching, transactions) and Hibernate entity interceptors for auditing and immutability.
tags:
  - aop
  - hibernate
  - interceptors
  - auditing
timestamp: 2026-09-03T16:31:56-04:00
source_files:
  - api/src/main/java/org/openmrs/aop/AOPConfig.java
  - api/src/main/java/org/openmrs/aop/RequiredDataAdvice.java
  - api/src/main/java/org/openmrs/aop/LoggingAdvice.java
  - api/src/main/java/org/openmrs/aop/OpenmrsServiceEventAdvice.java
  - api/src/main/java/org/openmrs/api/db/hibernate/AuditableInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/ChainingInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/ImmutableEntityInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/ImmutableObsInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/ImmutableOrderInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/DropMillisecondsHibernateInterceptor.java
  - api/src/main/java/org/openmrs/api/db/hibernate/EventInterceptor.java
generated_by: catalogify/0.10.1
open_questions:
  - "Are there any @Service beans in core or modules that intentionally opt out of RequiredDataAdvice, or is @Service always expected to trigger all core advisors?"
---

# Responsibilities

`AOPConfig` wires the Spring AOP advisor stack for every bean annotated with `@Service` in strict order: `AuthorizationAdvice` (1), `LoggingAdvice` (2), `RequiredDataAdvice` (3), `@EnableCaching` (4), and `@EnableTransactionManagement` (5). At the Hibernate session level, `ChainingInterceptor` composes `AuditableInterceptor`, `ImmutableEntityInterceptor` (`ImmutableObsInterceptor`, `ImmutableOrderInterceptor`), `DropMillisecondsHibernateInterceptor`, and `EventInterceptor` to enforce audit timestamps, immutability of clinical records, and domain event publication.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `AOPConfig.createAdvisor(Advice advice, Integer order)` | Wraps an `Advice` in a `StaticMethodMatcherPointcutAdvisor` matching `@Service` classes. |
| `AOPConfig.authorizationAdvisor(AuthorizationAdvice advice)` | Registers authorization advice at order `1`. |
| `AOPConfig.loggingAdvisor(LoggingAdvice advice)` | Registers service call/exception logging advice at order `2`. |
| `AOPConfig.requiredDataAdvisor(RequiredDataAdvice advice)` | Registers required-data handler advice at order `3`. |
| `RequiredDataAdvice.before(Method method, Object[] args, Object target)` | Populates `creator`, `dateCreated`, `voidedBy`, `retiredBy`, etc. via `RequiredDataHandler`s. |
| `RequiredDataAdvice.recursivelyHandle(...)` | Recursively applies `RequiredDataHandler`s across child collections on domain graphs. |
| `AuditableInterceptor` | Hibernate interceptor setting `creator`/`dateCreated` and `changedBy`/`dateChanged` on flush. |
| `ImmutableEntityInterceptor` | Base Hibernate interceptor preventing mutations to immutable entities (extended by `ImmutableObsInterceptor` and `ImmutableOrderInterceptor`). |
| `ChainingInterceptor` | Delegates Hibernate `Interceptor` callbacks across an ordered list of interceptors. |

# Dependencies

- `AOPConfig` delegates access control to [Security and Authorization](../modules/security-authorization.md) (`AuthorizationAdvice`).
- `AOPConfig` enables Spring caching backed by [Caching Layer](../modules/caching.md).
- Hibernate interceptors are attached to the `SessionFactory` managed by [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) and [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md).
- `RequiredDataAdvice` and `AuditableInterceptor` operate on `Auditable`, `Voidable`, and `Retireable` entities from [Base Domain Model](../data/base-domain-model.md).

# Gotchas

- `AOPConfig` replaces legacy XML `TransactionProxyFactoryBean` definitions; module-contributed advisors using `createAdvisor(Advice, Integer)` must use an order `> 100` (or `null`) so they do not interfere with core advisors (`AOPConfig`).
- `OpenmrsService` beans must be annotated with `@Service` for `AOPConfig` pointcuts to match; beans missing `@Service` historically bypassed interceptors (`84d47406c`, `#5310`).
- `ImmutableObsInterceptor` and `ImmutableOrderInterceptor` enforce clinical immutability at the Hibernate flush boundary; reverting `Obs` voiding/immutability fixes has historically caused regressions when saving `Encounter`s (`d4a619b30`).

# Citations

1. `84d47406c` (`#5310`) — Ensured all `OpenmrsService` implementing beans receive OpenMRS service method interceptors.
2. `d4a619b30` — Reverted revert of `Obs` voiding/immutability behavior when updating via `Encounter` save.
3. `bfbc32a68` (`#2965`) — Reverted earlier `Obs` JPA annotation migration affecting `AuditableInterceptor`.
