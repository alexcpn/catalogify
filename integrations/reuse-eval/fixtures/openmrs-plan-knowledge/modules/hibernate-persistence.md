---
type: Module
title: Hibernate Persistence and Base DAOs
description: Wraps Hibernate SessionFactory in DbSessionFactory/DbSession and provides generic CRUD and search base classes for all Hibernate DAOs.
tags:
  - hibernate
  - dao
  - persistence
  - jpa
timestamp: 2026-07-17T17:11:48-04:00
source_files:
  - api/src/main/java/org/openmrs/api/db/hibernate/DbSessionFactory.java
  - api/src/main/java/org/openmrs/api/db/hibernate/DbSession.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateSessionFactoryBean.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateUtil.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateOpenmrsObjectDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateOpenmrsDataDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateOpenmrsMetadataDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "Which remaining .hbm.xml mappings in hibernate.cfg.xml are still pending migration to JPA annotations in OpenMRS 3.0.0?"
---

# Responsibilities

This module bridges Spring's Hibernate integration (`HibernateSessionFactoryBean`) and OpenMRS's DAO layer. `DbSessionFactory` and `DbSession` provide a stable session wrapper across Hibernate major versions, while `HibernateOpenmrsObjectDAO`, `HibernateOpenmrsDataDAO`, and `HibernateOpenmrsMetadataDAO` implement generic persistence, UUID lookup, void/retire filtering, and JPA Criteria helpers. `HibernateUtil` supplies dialect detection, SQL wildcard escaping, proxy unwrapping, and attribute predicate builders.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `DbSessionFactory.getCurrentSession()` | Returns a `DbSession` wrapping the current Hibernate `Session`. |
| `DbSessionFactory.getHibernateSessionFactory()` | Exposes the underlying Hibernate `SessionFactory`. |
| `HibernateUtil.saveOrUpdate(Session session, T entity)` | Persists or merges an entity on the given Hibernate `Session`. |
| `HibernateUtil.getRealObjectFromProxy(T persistentObject)` | Unwraps a Hibernate proxy to its underlying entity instance. |
| `HibernateUtil.getUniqueEntityByUUID(SessionFactory sessionFactory, Class<T> entityClass, String uuid)` | Fetches a single entity by its immutable `uuid`. |
| `HibernateUtil.escapeSqlWildcards(final String oldString, SessionFactory sessionFactory)` | Escapes SQL LIKE wildcards according to the active database dialect. |
| `HibernateOpenmrsObjectDAO` | Generic DAO base class for `OpenmrsObject` entities. |
| `HibernateOpenmrsDataDAO` | Generic DAO base class adding `voided` filtering for `OpenmrsData`. |
| `HibernateOpenmrsMetadataDAO` | Generic DAO base class adding `retired` filtering for `OpenmrsMetadata`. |

# Dependencies

- Configured by [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`hibernate.cfg.xml`, `hibernate.default.properties`, `OpenmrsApplicationContextConfig`).
- Attaches Hibernate interceptors from [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`ChainingInterceptor`, `AuditableInterceptor`, `ImmutableEntityInterceptor`).
- Extended by all domain DAOs in [Services](../services/patient-person-service.md) and [Base Domain Model](../data/base-domain-model.md).

# Gotchas

- OpenMRS Core has migrated from legacy Hibernate Criteria API to JPA Criteria (`e3c3610cb`, `#4518`) and upgraded through Hibernate 6.x (`63ce2b2a7`, `#5062`) and Hibernate 7.2.3.Final (`9ce68800d`, `#5758`).
- `hibernate.cfg.xml` sets `jakarta.persistence.validation.mode` to `none` and `jakarta.persistence.sharedCache.mode` to `ENABLE_SELECTIVE`, relying on explicit service/validator checks and selective second-level caching.
- `HibernateUtil.getRealObjectFromProxy()` should be used whenever comparing or casting Hibernate-loaded associations to avoid proxy class mismatches.

# Citations

1. `9ce68800d` (`#5758`) — Upgraded Hibernate persistence layer to Spring 7.0.3 / Hibernate 7.2.3.Final.
2. `63ce2b2a7` (`#5062`) — Migrated Hibernate DAO base classes for Hibernate 6.x and Spring 6.x.
3. `e3c3610cb` (`#4518`) — Removed unused legacy Hibernate Criteria API in favor of JPA Criteria.
