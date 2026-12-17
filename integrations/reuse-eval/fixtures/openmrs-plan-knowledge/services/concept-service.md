---
type: Service
title: Concept Service
description: Manages the OpenMRS clinical concept dictionary, concept names, mappings, reference terms, and drugs via ConceptService and HibernateConceptDAO.
tags:
  - service
  - dao
  - concept
  - dictionary
timestamp: 2026-08-11T11:19:53-04:00
source_files:
  - api/src/main/java/org/openmrs/api/ConceptService.java
  - api/src/main/java/org/openmrs/api/impl/ConceptServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/ConceptDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateConceptDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "Which ConceptService methods populate or evict the conceptIdsByMapping Infinispan cache, and are bulk concept imports expected to clear it?"
---

# Responsibilities

`ConceptService` is the central service for OpenMRS's clinical terminology dictionary. It manages `Concept`, `ConceptNumeric`, `ConceptComplex`, `ConceptName`, `ConceptSet`, `ConceptAnswer`, `ConceptMap`, `ConceptReferenceTerm`, `ConceptSource`, and `Drug` entities, including criteria-based concept search (`ConceptSearchCriteria`), stop-word filtering, and concept retirement/purging guards.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `ConceptService.saveConcept(Concept concept)` | Validates and persists a `Concept` (or `ConceptNumeric`/`ConceptComplex`). |
| `ConceptService.getConcept(Integer conceptId)` | Fetches a `Concept` by primary key. |
| `ConceptService.getConceptByUuid(String uuid)` | Fetches a `Concept` by immutable `uuid`. |
| `ConceptService.getConcepts(ConceptSearchCriteria conceptSearchCriteria)` | Executes structured concept searches using `ConceptSearchCriteria`. |
| `ConceptService.retireConcept(Concept conceptOrConceptNumeric, String reason)` | Marks a `Concept` retired without breaking historical clinical references. |
| `ConceptService.purgeConcept(Concept conceptOrConceptNumeric)` | Permanently deletes an unused `Concept`. |
| `ConceptService.saveDrug(Drug drug)` | Persists a `Drug` formulary entry linked to a `Concept`. |

# Dependencies

- Operates on entities in [Concept Dictionary Model](../data/concept-dictionary-model.md).
- Uses [Caching Layer](../modules/caching.md) (`conceptIdsByMapping` cache) and [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) (`DbSessionFactory`).
- Protected by [Security and Authorization](../modules/security-authorization.md) and [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md).

# Gotchas

- `ConceptServiceImpl` uses `java-uuid-generator` for deterministic/time-ordered UUID generation rather than `UUID.randomUUID()` (`8bb5c2e9e`, `#6391`).
- Concept dictionary locking (`ConceptsLockedException`) and in-use checks (`ConceptInUseException`, `ConceptNameInUseException`) prevent destructive edits to concepts referenced by clinical observations or orders.

# Citations

1. `8bb5c2e9e` (`#6391`) — Switched entity UUID generation in `ConceptServiceImpl` to `java-uuid-generator`.
2. `b3a2fa0b2` (`#6079`) — Added `ConceptSearchCriteria` support to `ConceptService`.
