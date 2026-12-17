---
type: Data Model
title: Base Domain Model
description: Defines the foundational OpenMRS entity hierarchy separating patient/clinical data (voidable) from system metadata (retireable) and auditing contracts.
tags:
  - data-model
  - domain
  - auditing
  - jpa
timestamp: 2026-08-11T11:19:53-04:00
source_files:
  - api/src/main/java/org/openmrs/OpenmrsObject.java
  - api/src/main/java/org/openmrs/BaseOpenmrsObject.java
  - api/src/main/java/org/openmrs/BaseOpenmrsData.java
  - api/src/main/java/org/openmrs/BaseOpenmrsMetadata.java
  - api/src/main/java/org/openmrs/BaseChangeableOpenmrsData.java
  - api/src/main/java/org/openmrs/BaseChangeableOpenmrsMetadata.java
  - api/src/main/java/org/openmrs/BaseCustomizableData.java
  - api/src/main/java/org/openmrs/BaseCustomizableMetadata.java
  - api/src/main/java/org/openmrs/Auditable.java
  - api/src/main/java/org/openmrs/Voidable.java
  - api/src/main/java/org/openmrs/Retireable.java
generated_by: catalogify/0.10.1
open_questions:
  - "Are all new clinical entities expected to extend BaseChangeableOpenmrsData or BaseOpenmrsData when immutability is desired?"
---

# Overview

OpenMRS splits its domain model into **Data** (patient- and person-specific records that are **voided** on soft delete) and **Metadata** (descriptive/dictionary records that are **retired** on soft delete). Both inherit from `BaseOpenmrsObject`, which provides a non-null `uuid` column (`length = 38`, `updatable = false`), `@MappedSuperclass`, Hibernate Envers `@Audited`, and proxy-safe `equals`/`hashCode` based on `uuid` and `Hibernate.getClass()`.

# Key Types

| Type | Role |
| --- | --- |
| `OpenmrsObject` / `BaseOpenmrsObject` | Root contract providing `id`, `uuid`, and proxy-aware `equals()`/`hashCode()`. |
| `BaseOpenmrsData` | Abstract `Voidable` + `Auditable` base for clinical/patient data (`creator`, `dateCreated`, `voided`, `voidedBy`, `dateVoided`, `voidReason`). |
| `BaseOpenmrsMetadata` | Abstract `Retireable` + `Auditable` base for reference metadata (`name`, `description`, `retired`, `retiredBy`, `dateRetired`, `retireReason`). |
| `BaseChangeableOpenmrsData` / `BaseChangeableOpenmrsMetadata` | Subclasses implementing `Changeable` (`changedBy`, `dateChanged`). |
| `BaseCustomizableData` / `BaseCustomizableMetadata` | Subclasses adding `Customizable<A>` attribute collections. |
| `Auditable`, `Voidable`, `Retireable` | Behavioral interfaces inspected by `RequiredDataAdvice` and `AuditableInterceptor`. |

# Dependencies

- Populated and enforced by [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) (`RequiredDataAdvice`, `AuditableInterceptor`, `ImmutableEntityInterceptor`).
- Queried with voided/retired filters by [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) (`HibernateOpenmrsDataDAO`, `HibernateOpenmrsMetadataDAO`).

# Citations

1. `b54304f90` — Applied codebase-wide style/formatting rules across `BaseOpenmrsObject` and subclasses.
