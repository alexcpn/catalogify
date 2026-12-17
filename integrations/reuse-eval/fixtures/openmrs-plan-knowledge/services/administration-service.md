---
type: Service
title: Administration, Location, and Datatype Services
description: Manages global properties, system variables, locations, and custom datatypes via AdministrationService, LocationService, and DatatypeService.
tags:
  - service
  - dao
  - administration
  - location
timestamp: 2026-09-28T18:37:23+05:30
source_files:
  - api/src/main/java/org/openmrs/api/AdministrationService.java
  - api/src/main/java/org/openmrs/api/impl/AdministrationServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/AdministrationDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateAdministrationDAO.java
  - api/src/main/java/org/openmrs/api/LocationService.java
  - api/src/main/java/org/openmrs/api/impl/LocationServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/LocationDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateLocationDAO.java
  - api/src/main/java/org/openmrs/api/DatatypeService.java
  - api/src/main/java/org/openmrs/api/impl/DatatypeServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/DatatypeDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateDatatypeDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "Which GlobalProperty keys trigger expensive cache or listener reloads when modified at runtime?"
---

# Responsibilities

`AdministrationService`, `LocationService`, and `DatatypeService` provide core platform configuration and metadata management. `AdministrationService` manages `GlobalProperty` values, notifies `GlobalPropertyListener`s on changes, and exposes system/environment diagnostics and serializer whitelist configuration. `LocationService` manages the hierarchical `Location` and `LocationTag` tree, while `DatatypeService` manages `CustomDatatype` and `CustomDatatypeHandler` registrations.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `AdministrationService.getGlobalProperty(String propertyName)` | Reads a `GlobalProperty` value by name. |
| `AdministrationService.getGlobalProperty(String propertyName, String defaultValue)` | Reads a `GlobalProperty` with a fallback default. |
| `AdministrationService.getGlobalPropertyObject(String propertyName)` | Returns the full `GlobalProperty` entity. |
| `AdministrationService.getSystemVariables()` | Returns OpenMRS runtime/system variables. |
| `AdministrationService.getSystemInformation()` | Returns grouped diagnostic metadata about Java, DB, and modules. |
| `LocationService` | Manages `Location`, `LocationTag`, `LocationAttribute`, and `LocationSearchCriteria` queries. |
| `DatatypeService` | Resolves `CustomDatatype` and `CustomDatatypeHandler` implementations. |

# Dependencies

- Persists `GlobalProperty` and `Location` from [Security and Administration Model](../data/security-admin-model.md).
- Uses [Caching Layer](../modules/caching.md) (`serializerWhiteListTypes` cache).
- Registered as a `GlobalPropertyListener` in [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`applicationContext-service.xml`).

# Gotchas

- `AdministrationServiceImpl` and `GlobalPropertyListener`s execute whenever global properties change; caching `getSearchLocales()` in `AdministrationServiceImpl` / `UserServiceImpl` caused stale locale bugs and was reverted twice (`e72845c86`, `1d88e4f4c`).

# Citations

1. `e72845c86` — Reverted caching of `getSearchLocales()` across `AdministrationServiceImpl` and `UserServiceImpl`.
2. `1d88e4f4c` — Earlier revert of `getSearchLocales()` caching.
