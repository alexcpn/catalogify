---
type: Service
title: Order and Medication Dispense Services
description: Manages clinical orders, order sets, order number generation, and medication dispenses via OrderService, OrderSetService, and MedicationDispenseService.
tags:
  - service
  - dao
  - orders
  - medication
timestamp: 2026-03-12T13:05:09-04:00
source_files:
  - api/src/main/java/org/openmrs/api/OrderService.java
  - api/src/main/java/org/openmrs/api/impl/OrderServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/OrderDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateOrderDAO.java
  - api/src/main/java/org/openmrs/api/OrderSetService.java
  - api/src/main/java/org/openmrs/api/impl/OrderSetServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/OrderSetDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateOrderSetDAO.java
  - api/src/main/java/org/openmrs/api/MedicationDispenseService.java
  - api/src/main/java/org/openmrs/api/impl/MedicationDispenseServiceImpl.java
  - api/src/main/java/org/openmrs/api/db/MedicationDispenseDAO.java
  - api/src/main/java/org/openmrs/api/db/hibernate/HibernateMedicationDispenseDAO.java
generated_by: catalogify/0.10.1
open_questions:
  - "How does OrderServiceImpl coordinate order number generation when custom OrderNumberGenerator beans are registered by modules?"
---

# Responsibilities

`OrderService`, `OrderSetService`, and `MedicationDispenseService` handle the lifecycle of clinical orders (`Order`, `DrugOrder`, `TestOrder`, `ReferralOrder`), reusable `OrderSet` templates, and `MedicationDispense` fulfillment records. `OrderServiceImpl` enforces order action semantics (`NEW`, `REVISE`, `DISCONTINUE`, `RENEW`), linked orders, care-setting/order-type validation, and order number generation (`OrderNumberGenerator`).

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `OrderService.saveOrder(Order order, OrderContext orderContext)` | Validates and saves a clinical order, generating an order number and handling revisions/discontinuations. |
| `OrderService.saveRetrospectiveOrder(Order order, OrderContext orderContext)` | Saves a historical order without standard active-date restrictions. |
| `OrderService.voidOrder(Order order, String voidReason)` | Voids an order and updates linked order state. |
| `OrderService.getOrder(Integer orderId)` | Fetches an `Order` by primary key. |
| `OrderService.getOrderByUuid(String uuid)` | Fetches an `Order` by `uuid`. |
| `OrderSetService` | Manages `OrderSet` and `OrderSetMember` templates. |
| `MedicationDispenseService` | Manages `MedicationDispense` records linked to `DrugOrder`s. |

# Dependencies

- Persists entities from [Orders and Clinical Events Model](../data/order-clinical-model.md).
- Immutability is enforced by `ImmutableOrderInterceptor` in [AOP Advice and Hibernate Interceptors](../modules/aop-interceptors.md).
- Listens to global property changes via [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`openmrsEventListeners` in `applicationContext-service.xml`).

# Gotchas

- `OrderServiceImpl.getNewOrderNumber()` is annotated with `NOT_SUPPORTED` transaction propagation (`37a7621b1`, `#5849`) so order number generation does not deadlock or roll back inside an enclosing order-save transaction.
- `Order`s are immutable once persisted; revisions or discontinuations create new `Order` records linked via `previousOrder` rather than mutating existing rows in place.

# Citations

1. `37a7621b1` (`#5849`) — Made `OrderServiceImpl#getNewOrderNumber` transactionally `NOT_SUPPORTED`.
2. `1ecd30fc0` (`#5736`) — Added support for creating linked orders in `OrderServiceImpl`.
