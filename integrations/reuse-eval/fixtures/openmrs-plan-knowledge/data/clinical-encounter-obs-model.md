---
type: Data Model
title: Clinical Encounter, Visit, and Obs Model
description: Models patient visits, clinical encounters, observations (including obs groups and revisions), and data-entry forms/fields.
tags:
  - data-model
  - encounter
  - visit
  - obs
  - forms
timestamp: 2026-08-14T11:07:23-04:00
source_files:
  - api/src/main/java/org/openmrs/Encounter.java
  - api/src/main/java/org/openmrs/EncounterType.java
  - api/src/main/java/org/openmrs/EncounterRole.java
  - api/src/main/java/org/openmrs/EncounterProvider.java
  - api/src/main/java/org/openmrs/Visit.java
  - api/src/main/java/org/openmrs/VisitType.java
  - api/src/main/java/org/openmrs/Obs.java
  - api/src/main/java/org/openmrs/Form.java
  - api/src/main/java/org/openmrs/Field.java
  - api/src/main/java/org/openmrs/FormField.java
generated_by: catalogify/0.10.1
---

# Overview

`Visit` represents an overarching episode of care (`startDatetime` to `stopDatetime`, typed by `VisitType`) containing one or more `Encounter`s. Each `Encounter` records a clinical interaction (`EncounterType`, `Location`, `Form`, `EncounterProvider`s with `EncounterRole`s) and groups `Obs` (observations) and `Order`s. `Obs` supports typed values (numeric, coded `Concept`, text, datetime, complex data), hierarchical grouping (`obsGroup` / `groupMembers`), and immutable revision chains (`previousVersion`).

# Key Entities

| Entity | Purpose |
| --- | --- |
| `Visit` / `VisitType` | Groups related `Encounter`s within a patient care episode. |
| `Encounter` / `EncounterType` | Single clinical event linking `Patient`, `Location`, `Form`, `Obs`, and `Order`s. |
| `EncounterProvider` / `EncounterRole` | Associates `Provider`s and their roles with an `Encounter`. |
| `Obs` | Immutable clinical observation coded by `Concept` with typed value fields and `previousVersion` revision link. |
| `Form` / `FormField` / `Field` | Metadata describing data-entry forms and their concept-backed fields. |

# Dependencies

- Extends [Base Domain Model](../data/base-domain-model.md).
- Coded by [Concept Dictionary Model](../data/concept-dictionary-model.md) (`Concept`) and linked to [Patient and Person Model](../data/patient-person-model.md) (`Patient`).
- Managed by [Encounter and Visit Services](../services/encounter-visit-service.md), [Observation Service](../services/obs-service.md), and [Clinical and Auxiliary Services](../services/clinical-auxiliary-services.md) (`FormService`).
- `Obs.hbm.xml`, `Form.hbm.xml`, and `FormField.hbm.xml` remain in `hibernate.cfg.xml` ([Spring and Hibernate Configuration](../operations/spring-hibernate-config.md)).
