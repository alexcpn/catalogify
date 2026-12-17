---
type: Data Model
title: Concept Dictionary Model
description: Models clinical terminology concepts, multilingual names, coded answers, concept sets, numeric ranges, complex concepts, and external terminology mappings.
tags:
  - data-model
  - concept
  - terminology
  - dictionary
timestamp: 2026-08-14T11:07:23-04:00
source_files:
  - api/src/main/java/org/openmrs/Concept.java
  - api/src/main/java/org/openmrs/ConceptName.java
  - api/src/main/java/org/openmrs/ConceptDescription.java
  - api/src/main/java/org/openmrs/ConceptAnswer.java
  - api/src/main/java/org/openmrs/ConceptSet.java
  - api/src/main/java/org/openmrs/ConceptMap.java
  - api/src/main/java/org/openmrs/ConceptNumeric.java
  - api/src/main/java/org/openmrs/ConceptComplex.java
  - api/src/main/java/org/openmrs/ConceptDatatype.java
  - api/src/main/java/org/openmrs/ConceptClass.java
  - api/src/main/java/org/openmrs/ConceptSource.java
  - api/src/main/java/org/openmrs/ConceptReferenceTerm.java
generated_by: catalogify/0.10.1
---

# Overview

The Concept Dictionary is OpenMRS's semantic backbone: every clinical observation, order, diagnosis, and form field is coded by a `Concept`. Concepts carry locale-specific `ConceptName`s and `ConceptDescription`s, classify clinical meaning via `ConceptClass` and `ConceptDatatype`, group coded responses (`ConceptAnswer`) or panels (`ConceptSet`), and map to external vocabularies (e.g., SNOMED CT, LOINC, ICD-10) via `ConceptMap` -> `ConceptReferenceTerm` -> `ConceptSource`.

# Key Entities

| Entity | Purpose |
| --- | --- |
| `Concept` | Core terminology entry with `ConceptDatatype`, `ConceptClass`, names, answers, sets, and mappings. |
| `ConceptNumeric` | `Concept` subclass adding units and reference/critical/absolute numeric bounds. |
| `ConceptComplex` | `Concept` subclass pointing to a `ComplexObsHandler` key (e.g., `ImageHandler`). |
| `ConceptName` / `ConceptDescription` | Locale-scoped names (`FULLY_SPECIFIED`, `SHORT`, `SYNONYM`) and descriptions. |
| `ConceptAnswer` | Links a question `Concept` to valid coded answer `Concept`s or `Drug`s. |
| `ConceptSet` | Groups member `Concept`s into ordered panels/sets. |
| `ConceptMap` / `ConceptReferenceTerm` / `ConceptSource` | Maps internal concepts to external standard terminology codes (`ConceptMapType`). |

# Dependencies

- Extends [Base Domain Model](../data/base-domain-model.md).
- Managed by [Concept Service](../services/concept-service.md) (`ConceptService`).
- Referenced by clinical data in [Clinical Encounter, Visit, and Obs Model](../data/clinical-encounter-obs-model.md) and [Orders and Clinical Events Model](../data/order-clinical-model.md).
- `Concept.hbm.xml` remains in `hibernate.cfg.xml` while `ConceptName` (`2ad67d8b2`) and `ConceptSet` (`06667bece`) have migrated to JPA annotations.

# Citations

1. `2ad67d8b2` (`#5827`) — Migrated `ConceptName` from `.hbm.xml` to JPA annotations.
2. `06667bece` (`#5717`) — Migrated `ConceptSet` from `.hbm.xml` to JPA annotations.
