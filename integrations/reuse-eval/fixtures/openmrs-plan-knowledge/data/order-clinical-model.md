---
type: Data Model
title: Orders and Clinical Events Model
description: Models clinical orders (drug, test, referral), medication dispenses, conditions, diagnoses, allergies, and program enrollments.
tags:
  - data-model
  - orders
  - conditions
  - allergies
timestamp: 2026-08-14T11:07:23-04:00
source_files:
  - api/src/main/java/org/openmrs/Order.java
  - api/src/main/java/org/openmrs/DrugOrder.java
  - api/src/main/java/org/openmrs/TestOrder.java
  - api/src/main/java/org/openmrs/ReferralOrder.java
  - api/src/main/java/org/openmrs/OrderType.java
  - api/src/main/java/org/openmrs/OrderFrequency.java
  - api/src/main/java/org/openmrs/Drug.java
  - api/src/main/java/org/openmrs/MedicationDispense.java
  - api/src/main/java/org/openmrs/Condition.java
  - api/src/main/java/org/openmrs/Diagnosis.java
  - api/src/main/java/org/openmrs/Allergy.java
  - api/src/main/java/org/openmrs/PatientProgram.java
generated_by: catalogify/0.10.1
---

# Overview

This domain group models longitudinal clinical actions and patient state: `Order` (and its subclasses `DrugOrder`, `TestOrder`, `ReferralOrder`), `MedicationDispense` fulfillment, `Condition`s (active/inactive problem list), `Diagnosis` (encounter-level coded diagnoses), `Allergy` (allergen, severity, reactions), and `PatientProgram` (program enrollment and workflow state transitions).

# Key Entities

| Entity | Purpose |
| --- | --- |
| `Order` | Immutable clinical order with `Action` (`NEW`, `REVISE`, `DISCONTINUE`, `RENEW`), `CareSetting`, `OrderType`, and `previousOrder`. |
| `DrugOrder` | `Order` subclass specifying `Drug`, dosing instructions, dose/units, route, and `OrderFrequency`. |
| `TestOrder` / `ReferralOrder` | `Order` subclasses for laboratory/diagnostic tests and clinical referrals. |
| `Drug` | Formulary medication linked to a `Concept` with strength and dosage form. |
| `MedicationDispense` | Records medication dispensing against a `DrugOrder`. |
| `Condition` | Longitudinal patient condition with `ConditionClinicalStatus` and `ConditionVerificationStatus`. |
| `Diagnosis` | Encounter-linked diagnosis (`CodedOrFreeText`) with rank and certainty. |
| `Allergy` | Patient allergy record with `Allergen`, `AllergySeverity`, and `AllergyReaction`s. |
| `PatientProgram` | Enrolls a `Patient` in a `Program` and tracks `PatientState`s. |

# Dependencies

- Extends [Base Domain Model](../data/base-domain-model.md).
- References `Patient` ([Patient and Person Model](../data/patient-person-model.md)), `Concept` ([Concept Dictionary Model](../data/concept-dictionary-model.md)), and `Encounter` ([Clinical Encounter, Visit, and Obs Model](../data/clinical-encounter-obs-model.md)).
- Managed by [Order and Medication Dispense Services](../services/order-service.md) and [Clinical and Auxiliary Services](../services/clinical-auxiliary-services.md).
