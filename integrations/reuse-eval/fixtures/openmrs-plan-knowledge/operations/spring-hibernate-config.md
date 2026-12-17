---
type: Configuration
title: Spring and Hibernate Configuration
description: Defines Spring application context XML/Java configuration, Hibernate SessionFactory mappings, c3p0 connection pooling, and Spring MVC servlet wiring.
tags:
  - spring
  - hibernate
  - configuration
  - c3p0
timestamp: 2026-07-17T17:11:48-04:00
source_files:
  - api/src/main/resources/applicationContext-service.xml
  - api/src/main/java/org/openmrs/api/OpenmrsApplicationContextConfig.java
  - api/src/main/resources/hibernate.cfg.xml
  - api/src/main/resources/hibernate.default.properties
  - api/src/main/resources/c3p0-config.xml
  - web/src/main/resources/openmrs-servlet.xml
  - web/src/main/java/org/openmrs/web/WebConfig.java
generated_by: catalogify/0.10.1
open_questions:
  - "Which beans in applicationContext-service.xml are still blocked from migrating to OpenmrsApplicationContextConfig due to module XML overrides?"
---

# Overview

OpenMRS Core 3.0.0 uses a hybrid Spring configuration: legacy XML (`applicationContext-service.xml` and `openmrs-servlet.xml`) coexists with Java `@Configuration` classes (`OpenmrsApplicationContextConfig`, `AOPConfig`, `CacheConfig`, `WebConfig`) as the codebase gradually migrates away from XML.

# Key Configuration Files

| File | Purpose |
| --- | --- |
| `api/src/main/resources/applicationContext-service.xml` | Wires `serviceContext`, `context`, `openmrsPasswordEncoder`, `openmrsEventListeners`, and module `mappingJarResources`. |
| `api/src/main/java/org/openmrs/api/OpenmrsApplicationContextConfig.java` | Java `@Configuration` providing `transactionManager`, `taskExecutor`, `handlers` (`ComplexObsHandler`), `identifierValidators`, `serializerList`, `mutableResourceBundleMessageSource`, and `propertySourcesPlaceholderConfigurer`. |
| `api/src/main/resources/hibernate.cfg.xml` | Lists remaining `.hbm.xml` mappings alongside JPA-annotated entity classes (`ObsReferenceRange`, `ConceptReferenceRange`, `OutboxEvent`), and disables Jakarta Bean Validation (`jakarta.persistence.validation.mode=none`). |
| `api/src/main/resources/hibernate.default.properties` | Default Hibernate dialect/cache/connection properties overridden by `openmrs-runtime.properties`. |
| `api/src/main/resources/c3p0-config.xml` | Default c3p0 JDBC connection pool settings (pool sizes, idle test periods). |
| `web/src/main/resources/openmrs-servlet.xml` | Legacy Spring MVC XML configuration paired with `WebConfig`. |
| `web/src/main/java/org/openmrs/web/WebConfig.java` | `@EnableWebMvc` configuration for view resolvers, message converters, multipart handling, and `OpenmrsBindingInitializer`. |

# Dependencies

- `OpenmrsApplicationContextConfig` works alongside [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`AOPConfig`) and [Caching Layer](../modules/caching.md) (`CacheConfig`).
- `hibernate.cfg.xml` feeds [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) (`HibernateSessionFactoryBean`).
- `applicationContext-service.xml` wires [API Context and Daemon](../modules/api-context.md) (`ServiceContext`, `Context`) and [Security and Authorization](../modules/security-authorization.md) (`OpenmrsDelegatingPasswordEncoder`).

# Citations

1. `375abbe5b` — Updated `hibernate.cfg.xml` entity mappings during JPA migration follow-up.
2. `1c43df636` (`#5823`) — Migrated `Provider` from `.hbm.xml` to JPA annotations, removing it from `hibernate.cfg.xml`.
