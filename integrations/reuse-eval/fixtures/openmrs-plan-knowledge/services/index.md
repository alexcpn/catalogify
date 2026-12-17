# Services

* [Patient and Person Services](patient-person-service.md) - Manages patient demographics, identifiers, patient merging, person records, relationships, and person attributes via PatientService and PersonService.
* [Concept Service](concept-service.md) - Manages the OpenMRS clinical concept dictionary, concept names, mappings, reference terms, and drugs via ConceptService and HibernateConceptDAO.
* [Encounter and Visit Services](encounter-visit-service.md) - Manages clinical encounters, encounter types/roles, and patient visits via EncounterService and VisitService.
* [Observation Service](obs-service.md) - Manages clinical observations, observation revisions, voiding, and complex observation binary/text handlers via ObsService.
* [Order and Medication Dispense Services](order-service.md) - Manages clinical orders, order sets, order number generation, and medication dispenses via OrderService, OrderSetService, and MedicationDispenseService.
* [Administration, Location, and Datatype Services](administration-service.md) - Manages global properties, system variables, locations, and custom datatypes via AdministrationService, LocationService, and DatatypeService.
* [User Service and Context DAO](user-service.md) - Manages user accounts, roles, privileges, password resets, and low-level authentication queries via UserService and ContextDAO.
* [Clinical and Auxiliary Services](clinical-auxiliary-services.md) - Covers ConditionService, DiagnosisService, FormService, ProgramWorkflowService, ProviderService, CohortService, and SerializationService with their DAOs.
