---
type: Service
title: Patient and Person Services
description: Manages patient demographics, identifiers, patient merging, person records, relationships, and person attributes via PatientService and PersonService.
tags:
  - service
  - dao
  - patient
  - person
timestamp: 2026-08-11T11:19:53-04:00
source_files:
  - api/src/main/java/org/openmrs/api/PatientService.java
  - api/src/main/java/org/openmrs/api/impl/PatientServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/PatientDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernatePatientDAO.java
  - api/src/main/java/org/openmrs/api/PersonService.java
  - api/src/main/java/org/openmrs/api/impl/PersonServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/PersonDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernatePersonDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "During PatientService.mergePatients(), which clinical records (visits, encounters, orders, conditions) require custom merge handlers versus generic void-and-reparent?"
---

# Responsibilities

`PatientService` and `PersonService` own patient and person lifecycle operations, identifier validation/uniqueness enforcement, person attributes, relationships, and patient merging (`mergePatients`). `PatientServiceImpl` and `PersonServiceImpl` enforce `@Authorized` privileges and business rules before delegating persistence and Hibernate Search/Criteria queries to `HibernatePatientDAO` and `HibernatePersonDAO`.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `PatientService.savePatient(Patient patient)` | Creates or updates a `Patient` after validating identifiers and demographics. |
| `PatientService.getPatient(Integer patientId)` | Loads a `Patient` by primary key. |
| `PatientService.getPatientByUuid(String uuid)` | Loads a `Patient` by immutable `uuid`. |
| `PatientService.getPatients(String name, String identifier, List<PatientIdentifierType> identifierTypes, boolean matchIdentifierExactly)` | Searches patients by name and/or identifier. |
| `PatientService.voidPatient(Patient patient, String reason)` | Soft-deletes a `Patient` and records `voidReason`. |
| `PatientService.purgePatient(Patient patient)` | Permanently deletes a `Patient` from the database. |
| `PersonService` | Service interface managing `Person`, `PersonName`, `PersonAddress`, `PersonAttribute`, and `Relationship`. |

# Dependencies

- Persists entities defined in [Patient and Person Model](../data/patient-person-model.md).
- Uses [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) (`DbSessionFactory`) and [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`RequiredDataAdvice` for `creator`/`voidedBy` handling).
- Protected by [Security and Authorization](../modules/security-authorization.md) (`@Authorized`).
- Uses [Administration, Location, and Datatype Services](../services/administration-service.md) for identifier validation/default location settings.

# Gotchas

- `PatientService.mergePatients()` must account for `Visit`s alongside `Encounter`s; an earlier merge change that ignored visits had to be reverted (`d6b5b72f2`).
- Identifier searches must handle alpha-only identifiers carefully; a change in `HibernatePatientDAO` / `PatientSearchCriteria` that broke letter-only identifier matching was reverted (`539307a08`).

# Citations

1. `d6b5b72f2` — Reverted `PatientServiceImpl` merge change that ignored visits.
2. `539307a08` — Reverted `PatientServiceImpl` / `HibernatePatientDAO` identifier search regression for letter-only identifiers.
