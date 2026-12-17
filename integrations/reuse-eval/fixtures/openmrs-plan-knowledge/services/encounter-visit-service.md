---
type: Service
title: Encounter and Visit Services
description: Manages clinical encounters, encounter types/roles, and patient visits via EncounterService and VisitService.
tags:
  - service
  - dao
  - encounter
  - visit
timestamp: 2026-08-11T11:19:53-04:00
source_files:
  - api/src/main/java/org/openmrs/api/EncounterService.java
  - api/src/main/java/org/openmrs/api/impl/EncounterServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/EncounterDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateEncounterDAO.java
  - api/src/main/java/org/openmrs/api/VisitService.java
  - api/src/main/java/org/openmrs/api/impl/VisitServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/VisitDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateVisitDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "How does EncounterServiceImpl select or auto-create a Visit when EncounterVisitHandler is configured via global properties?"
---

# Responsibilities

`EncounterService` and `VisitService` manage clinical encounters (`Encounter`, `EncounterType`, `EncounterRole`, `EncounterProvider`) and the overarching patient visits (`Visit`, `VisitType`) that group them. `EncounterServiceImpl` coordinates encounter validation, visit assignment handlers, and cascading operations across attached `Obs` and `Order` collections.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `EncounterService.saveEncounter(Encounter encounter)` | Persists an `Encounter` and its associated `Obs` and `Order`s. |
| `EncounterService.getEncounter(Integer encounterId)` | Retrieves an `Encounter` by primary key. |
| `EncounterService.getEncounterByUuid(String uuid)` | Retrieves an `Encounter` by `uuid`. |
| `EncounterService.getEncountersByPatient(Patient patient)` | Lists non-voided encounters for a `Patient`. |
| `EncounterService.getEncounters(EncounterSearchCriteria encounterSearchCriteria)` | Searches encounters using `EncounterSearchCriteria`. |
| `VisitService` | Service interface managing `Visit`, `VisitType`, and `VisitAttribute`s. |

# Dependencies

- Persists domain types from [Clinical Encounter, Visit, and Obs Model](../data/clinical-encounter-obs-model.md).
- Coordinates with [Observation Service](../services/obs-service.md) and [Order and Medication Dispense Services](../services/order-service.md) when saving encounters with child observations or orders.
- Uses [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) and [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md).

# Gotchas

- Saving an `Encounter` can update or void child `Obs`; `HibernateEncounterDAO` and `ImmutableObsInterceptor` interact closely during encounter updates, and regressions in `Obs` voiding on encounter save have required careful fixes (`d4a619b30`).

# Citations

1. `d4a619b30` — Restored `Obs` voiding behavior when updated via saving an `Encounter`.
