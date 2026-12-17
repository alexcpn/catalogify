---
type: Data Model
title: Security and Administration Model
description: Models users, roles, privileges, locations, global properties, providers, and patient cohorts in OpenMRS Core.
tags:
  - data-model
  - security
  - user
  - location
  - metadata
timestamp: 2026-09-28T18:37:23+05:30
source_files:
  - api/src/main/java/org/openmrs/User.java
  - api/src/main/java/org/openmrs/Role.java
  - api/src/main/java/org/openmrs/Privilege.java
  - api/src/main/java/org/openmrs/Location.java
  - api/src/main/java/org/openmrs/LocationTag.java
  - api/src/main/java/org/openmrs/GlobalProperty.java
  - api/src/main/java/org/openmrs/Provider.java
  - api/src/main/java/org/openmrs/Cohort.java
  - api/src/main/java/org/openmrs/CohortMembership.java
generated_by: catalogify/0.10.1
---

# Overview

These entities define OpenMRS's security principals, organizational hierarchy, system configuration, and clinical cohorts: `User` (linked to `Person`, holding `Role`s), `Role` (supporting hierarchical `inheritedRoles` and `Privilege`s), `Location` (parent/child facility tree with `LocationTag`s), `GlobalProperty` (runtime key-value settings), `Provider` (clinical staff), and `Cohort` / `CohortMembership` (time-bounded patient groups).

# Key Entities

| Entity | Purpose |
| --- | --- |
| `User` | System account linked to a `Person`, `username`, `systemId`, `Role`s, and `userProperties`. |
| `Role` | Named role carrying `Privilege`s and `inheritedRoles` (resolved by `RolePrivilegeCache`). |
| `Privilege` | Fine-grained authorization capability checked by `AuthorizationAdvice`. |
| `Location` / `LocationTag` | Hierarchical care site/facility tree with parent/child links and tags. |
| `GlobalProperty` | Persistent runtime configuration key-value pair (`property`, `propertyValue`, optional `CustomDatatype`). |
| `Provider` | Clinical provider entity optionally linked to a `Person`. |
| `Cohort` / `CohortMembership` | Patient cohort and time-bounded membership records. |

# Dependencies

- `User`, `Role`, and `Privilege` are managed by [User Service and Context DAO](../services/user-service.md), cached by [Caching Layer](../modules/caching.md), and enforced by [Security and Authorization](../modules/security-authorization.md).
- `Location` and `GlobalProperty` are managed by [Administration, Location, and Datatype Services](../services/administration-service.md).
- `Provider` and `Cohort` are managed by [Clinical and Auxiliary Services](../services/clinical-auxiliary-services.md).
- `Location.childLocations` must not enable `orphanRemoval=true` in JPA mappings, as detaching child locations unintentionally deleted them (`b147e0dca`, `#6444`).

# Citations

1. `b147e0dca` (`#6444`) — Removed unintended `orphanRemoval=true` on `Location.childLocations` introduced during JPA migration.
2. `1c43df636` (`#5823`) — Migrated `Provider` from `.hbm.xml` to JPA annotations.
