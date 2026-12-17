---
type: Reference
title: OpenMRS Core Architecture Overview
description: High-level architecture of OpenMRS Core 3.0.0 across the api and web modules, covering domain models, services/DAOs, security, caching, Spring/Hibernate, and Liquibase migrations.
tags:
  - architecture
  - overview
  - openmrs
timestamp: 2026-09-28T18:37:23+05:30
source_files:
  - pom.xml
  - api/pom.xml
  - web/pom.xml
  - README.md
generated_by: catalogify/0.10.1
---

# Overview

OpenMRS Core (`org.openmrs:openmrs`, `3.0.0-SNAPSHOT`) is a multi-module Java medical record platform built on Spring Framework, Hibernate ORM (JPA), Infinispan caching, and Liquibase database migrations. The codebase separates core clinical/domain logic in `api/` from Jakarta Servlet / Spring MVC web lifecycle and module hosting in `web/`.

# Module Structure

| Area | Role | Concept |
| --- | --- | --- |
| API Context & Registry | Static service locator, thread-local `UserContext`, and `Daemon` execution | [API Context and Daemon](../modules/api-context.md) |
| Security & Authorization | Method-level `@Authorized` AOP checks, role/privilege resolution, password encoding | [Security and Authorization](../modules/security-authorization.md) |
| AOP & Entity Interceptors | Required-data population, logging, event advice, and Hibernate immutability/audit interceptors | [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md) |
| Caching | Infinispan cache manager (`apiCacheManager`) and flattened `RolePrivilegeCache` | [Caching Layer](../modules/caching.md) |
| Hibernate Persistence | `DbSessionFactory` / `DbSession` wrapper and generic Hibernate DAO hierarchy | [Hibernate Persistence and Base DAOs](../modules/hibernate-persistence.md) |
| Liquibase Migrations | Programmatic changelog discovery and execution via `DatabaseUpdater` | [Liquibase Migration Engine](../modules/liquibase-migrations.md) |
| Web Lifecycle & Spring MVC | `Listener` bootstrap, `DispatcherServlet`, `WebConfig`, and core servlet filters | [Web Lifecycle and Spring MVC](../modules/web-lifecycle.md) |
| Web Startup & Update Filters | First-time setup wizard, schema update gate, and startup error handling | [Web Startup, Initialization, and Update Filters](../modules/web-filters.md) |
| Web Module Hosting | Dynamic servlet, filter, JSP, and resource loading for `.omod` modules | [Web Module Integration](../modules/web-modules.md) |

# Domain Objects

| Domain Area | Key Entities | Concept |
| --- | --- | --- |
| Base Hierarchy | `BaseOpenmrsObject`, `BaseOpenmrsData`, `BaseOpenmrsMetadata`, `Auditable`, `Voidable`, `Retireable` | [Base Domain Model](../data/base-domain-model.md) |
| Patient & Person | `Patient`, `Person`, `PersonName`, `PersonAddress`, `PersonAttribute`, `PatientIdentifier` | [Patient and Person Model](../data/patient-person-model.md) |
| Concept Dictionary | `Concept`, `ConceptName`, `ConceptAnswer`, `ConceptSet`, `ConceptMap`, `ConceptNumeric` | [Concept Dictionary Model](../data/concept-dictionary-model.md) |
| Clinical Encounters & Obs | `Encounter`, `Visit`, `Obs`, `Form`, `FormField`, `Field` | [Clinical Encounter, Visit, and Obs Model](../data/clinical-encounter-obs-model.md) |
| Orders & Clinical Events | `Order`, `DrugOrder`, `TestOrder`, `MedicationDispense`, `Condition`, `Diagnosis`, `Allergy` | [Orders and Clinical Events Model](../data/order-clinical-model.md) |
| Security & Admin | `User`, `Role`, `Privilege`, `Location`, `GlobalProperty`, `Provider`, `Cohort` | [Security and Administration Model](../data/security-admin-model.md) |

# Services & DAOs

| Service Group | Key Services | Concept |
| --- | --- | --- |
| Patient & Person | `PatientService`, `PersonService` | [Patient and Person Services](../services/patient-person-service.md) |
| Concept Dictionary | `ConceptService` | [Concept Service](../services/concept-service.md) |
| Encounters & Visits | `EncounterService`, `VisitService` | [Encounter and Visit Services](../services/encounter-visit-service.md) |
| Observations | `ObsService` | [Observation Service](../services/obs-service.md) |
| Orders & Dispensing | `OrderService`, `OrderSetService`, `MedicationDispenseService` | [Order and Medication Dispense Services](../services/order-service.md) |
| Administration & Location | `AdministrationService`, `LocationService`, `DatatypeService` | [Administration, Location, and Datatype Services](../services/administration-service.md) |
| Users & Context | `UserService`, `ContextDAO` | [User Service and Context DAO](../services/user-service.md) |
| Clinical & Auxiliary | `ConditionService`, `DiagnosisService`, `FormService`, `ProgramWorkflowService`, `ProviderService`, `CohortService`, `SerializationService` | [Clinical and Auxiliary Services](../services/clinical-auxiliary-services.md) |

# Configuration & Operations

| Area | Scope | Concept |
| --- | --- | --- |
| Spring & Hibernate Config | `applicationContext-service.xml`, `OpenmrsApplicationContextConfig`, `hibernate.cfg.xml`, `WebConfig` | [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) |
| Liquibase Changesets | Core data/schema snapshots and versioned update changelogs (`1.9.x` through `3.0.x`) | [Liquibase Changesets and Snapshots](../operations/liquibase-changesets.md) |
