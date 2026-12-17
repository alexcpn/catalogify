---
type: Service
title: Observation Service
description: Manages clinical observations, observation revisions, voiding, and complex observation binary/text handlers via ObsService.
tags:
  - service
  - dao
  - obs
  - clinical
timestamp: 2026-08-20T12:57:34-04:00
source_files:
  - api/src/main/java/org/openmrs/api/ObsService.java
  - api/src/main/java/org/openmrs/api/impl/ObsServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/ObsDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateObsDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "When ObsService.saveObs() creates a revision of an existing immutable Obs, does it always void the previous Obs in the same transaction?"
---

# Responsibilities

`ObsService` manages clinical `Obs` records, including grouped observations, paged retrieval, revision tracking (`previousVersion`), voiding/purging, and delegation to `ComplexObsHandler`s (`ImageHandler`, `TextHandler`, `BinaryDataHandler`, `BinaryStreamHandler`) for complex observations.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `ObsService.saveObs(Obs obs, String changeMessage)` | Saves a new `Obs` or creates a new revision when modifying an existing `Obs`. |
| `ObsService.getObs(Integer obsId)` | Fetches an `Obs` by primary key. |
| `ObsService.getObsByUuid(String uuid)` | Fetches an `Obs` by `uuid`. |
| `ObsService.getRevisionObs(Obs initialObs)` | Returns the superseding revision of an `Obs`, if any. |
| `ObsService.voidObs(Obs obs, String reason)` | Voids an `Obs` with a required reason. |
| `ObsService.unvoidObs(Obs obs)` | Restores a voided `Obs`. |
| `ObsService.purgeObs(Obs obs, boolean cascade)` | Permanently deletes an `Obs` (and optionally its complex data / group members). |

# Dependencies

- Persists `Obs` from [Clinical Encounter, Visit, and Obs Model](../data/clinical-encounter-obs-model.md).
- Complex observation handlers are wired in [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`OpenmrsApplicationContextConfig.handlers`).
- Immutability on flush is enforced by `ImmutableObsInterceptor` in [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md).

# Gotchas

- `Obs` records are immutable once persisted: updating an existing `Obs` through `saveObs` voids the original and creates a new revision linked via `previousVersion`, enforced at the Hibernate layer (`d4a619b30`).
- Voiding or purging a complex `Obs` must succeed even if the underlying complex file is missing on disk (`5e15d52e5`, `#5502`).

# Citations

1. `5e15d52e5` (`#5502`) — Allowed void/purge of complex `Obs` without an existing file on disk.
2. `2ce847744` (`#6410`) — Added paging support to the `Obs` retrieval API.
3. `d4a619b30` — Preserved `Obs` voiding/immutability semantics during encounter saves.
