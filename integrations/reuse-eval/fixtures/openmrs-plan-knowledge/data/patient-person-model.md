---
type: Data Model
title: Patient and Person Model
description: Represents patients, persons, names, addresses, identifiers, person attributes, and interpersonal relationships in OpenMRS Core.
tags:
  - data-model
  - patient
  - person
  - identifiers
timestamp: 2026-08-14T11:07:23-04:00
source_files:
  - api/src/main/java/org/openmrs/Patient.java
  - api/src/main/java/org/openmrs/Person.java
  - api/src/main/java/org/openmrs/PersonName.java
  - api/src/main/java/org/openmrs/PersonAddress.java
  - api/src/main/java/org/openmrs/PersonAttribute.java
  - api/src/main/java/org/openmrs/PersonAttributeType.java
  - api/src/main/java/org/openmrs/PatientIdentifier.java
  - api/src/main/java/org/openmrs/PatientIdentifierType.java
  - api/src/main/java/org/openmrs/Relationship.java
  - api/src/main/java/org/openmrs/RelationshipType.java
generated_by: catalogify/0.10.1
---

# Overview

`Person` captures demographic identity (gender, birthdate, death status, `PersonName`s, `PersonAddress`es, `PersonAttribute`s), while `Patient` extends `Person` with clinical `PatientIdentifier`s (`PatientIdentifierType`). `Relationship` models typed links (`RelationshipType`) between two `Person`s (e.g., parent/child, provider/patient).

# Key Entities

| Entity | Purpose |
| --- | --- |
| `Person` | Base demographic entity holding names, addresses, attributes, and vital status. |
| `Patient` | Subclass of `Person` adding `PatientIdentifier` collections and patient-specific helpers. |
| `PersonName` | Structured person name (`givenName`, `middleName`, `familyName`, `preferred`). |
| `PersonAddress` | Structured address (`address1`, `cityVillage`, `stateProvince`, `country`, `preferred`). |
| `PersonAttribute` / `PersonAttributeType` | Extensible typed key-value attributes attached to a `Person`. |
| `PatientIdentifier` / `PatientIdentifierType` | Scoped patient identifiers (with optional `Location` and `IdentifierValidator`). |
| `Relationship` / `RelationshipType` | Directed relationship between `personA` and `personB` with start/end dates. |

# Dependencies

- Extends [Base Domain Model](../data/base-domain-model.md) (`BaseOpenmrsData` / `BaseOpenmrsMetadata`).
- Managed by [Patient and Person Services](../services/patient-person-service.md) (`PatientService`, `PersonService`).
- `PatientIdentifier` references `Location` in [Security and Administration Model](../data/security-admin-model.md).
- `Person.hbm.xml`, `PersonName.hbm.xml`, and `Patient.hbm.xml` are still mapped via `.hbm.xml` in [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`hibernate.cfg.xml`).
