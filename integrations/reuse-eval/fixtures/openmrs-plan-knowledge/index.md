---
okf_version: "0.1"
---

# Architecture

* [OpenMRS Core Architecture Overview](architecture/overview.md) - High-level architecture of OpenMRS Core 3.0.0 across the api and web modules, covering domain models, services/DAOs, security, caching, Spring/Hibernate, and Liquibase migrations.

# Modules

* [API Context and Daemon](modules/api-context.md) - Provides the static Context service locator, ServiceContext registry, thread-local UserContext, and Daemon privileged execution for OpenMRS Core.
* [Security and Authorization](modules/security-authorization.md) - Enforces @Authorized method-level privileges via AOP, resolves inherited role closures, and handles authentication and password encoding in OpenMRS Core.
* [AOP Advice and Hibernate Interceptors](modules/aop-interceptors.md) - Configures Spring AOP advisors (authorization, logging, required data, caching, transactions) and Hibernate entity interceptors for auditing and immutability.
* [Caching Layer](modules/caching.md) - Configures Infinispan as OpenMRS Core's Spring CacheManager and provides RolePrivilegeCache for flattened role-privilege resolution.
* [Hibernate Persistence and Base DAOs](modules/hibernate-persistence.md) - Wraps Hibernate SessionFactory in DbSessionFactory/DbSession and provides generic CRUD and search base classes for all Hibernate DAOs.
* [Liquibase Migration Engine](modules/liquibase-migrations.md) - Discovers versioned Liquibase changelogs and executes schema and core-data migrations programmatically via DatabaseUpdater.
* [Web Lifecycle and Spring MVC](modules/web-lifecycle.md) - Bootstraps OpenMRS inside a Jakarta Servlet container via Listener, configures Spring MVC in WebConfig/DispatcherServlet, and manages request/session filters.
* [Web Startup, Initialization, and Update Filters](modules/web-filters.md) - Intercepts incoming HTTP requests during first-time setup, database schema updates, or startup failures using Velocity-rendered wizard flows.
* [Web Module Integration](modules/web-modules.md) - Loads and unloads module servlets, servlet filters, JSPs, static resources, and Spring WebApplicationContext refreshes for OpenMRS .omod modules.

# Services

* [Patient and Person Services](services/patient-person-service.md) - Manages patient demographics, identifiers, patient merging, person records, relationships, and person attributes via PatientService and PersonService.
* [Concept Service](services/concept-service.md) - Manages the OpenMRS clinical concept dictionary, concept names, mappings, reference terms, and drugs via ConceptService and HibernateConceptDAO.
* [Encounter and Visit Services](services/encounter-visit-service.md) - Manages clinical encounters, encounter types/roles, and patient visits via EncounterService and VisitService.
* [Observation Service](services/obs-service.md) - Manages clinical observations, observation revisions, voiding, and complex observation binary/text handlers via ObsService.
* [Order and Medication Dispense Services](services/order-service.md) - Manages clinical orders, order sets, order number generation, and medication dispenses via OrderService, OrderSetService, and MedicationDispenseService.
* [Administration, Location, and Datatype Services](services/administration-service.md) - Manages global properties, system variables, locations, and custom datatypes via AdministrationService, LocationService, and DatatypeService.
* [User Service and Context DAO](services/user-service.md) - Manages user accounts, roles, privileges, password resets, and low-level authentication queries via UserService and ContextDAO.
* [Clinical and Auxiliary Services](services/clinical-auxiliary-services.md) - Covers ConditionService, DiagnosisService, FormService, ProgramWorkflowService, ProviderService, CohortService, and SerializationService with their DAOs.

# Data Models

* [Base Domain Model](data/base-domain-model.md) - Defines the foundational OpenMRS entity hierarchy separating patient/clinical data (voidable) from system metadata (retireable) and auditing contracts.
* [Patient and Person Model](data/patient-person-model.md) - Represents patients, persons, names, addresses, identifiers, person attributes, and interpersonal relationships in OpenMRS Core.
* [Concept Dictionary Model](data/concept-dictionary-model.md) - Models clinical terminology concepts, multilingual names, coded answers, concept sets, numeric ranges, complex concepts, and external terminology mappings.
* [Clinical Encounter, Visit, and Obs Model](data/clinical-encounter-obs-model.md) - Models patient visits, clinical encounters, observations (including obs groups and revisions), and data-entry forms/fields.
* [Orders and Clinical Events Model](data/order-clinical-model.md) - Models clinical orders (drug, test, referral), medication dispenses, conditions, diagnoses, allergies, and program enrollments.
* [Security and Administration Model](data/security-admin-model.md) - Models users, roles, privileges, locations, global properties, providers, and patient cohorts in OpenMRS Core.

# Operations and Configuration

* [Spring and Hibernate Configuration](operations/spring-hibernate-config.md) - Defines Spring application context XML/Java configuration, Hibernate SessionFactory mappings, c3p0 connection pooling, and Spring MVC servlet wiring.
* [Liquibase Changesets and Snapshots](operations/liquibase-changesets.md) - Organizes OpenMRS Core Liquibase schema-only and core-data snapshots alongside versioned update changelogs from 1.9.x through 3.0.x.
