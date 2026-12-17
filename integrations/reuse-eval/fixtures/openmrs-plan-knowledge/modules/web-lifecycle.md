---
type: Module
title: Web Lifecycle and Spring MVC
description: Bootstraps OpenMRS inside a Jakarta Servlet container via Listener, configures Spring MVC in WebConfig/DispatcherServlet, and manages request/session filters.
tags:
  - web
  - servlet
  - spring-mvc
  - lifecycle
timestamp: 2026-09-25T18:26:05+00:00
source_files:
  - web/src/main/java/org/openmrs/web/Listener.java
  - web/src/main/java/org/openmrs/web/WebConfig.java
  - web/src/main/java/org/openmrs/web/DispatcherServlet.java
  - web/src/main/java/org/openmrs/web/StaticDispatcherServlet.java
  - web/src/main/java/org/openmrs/web/WebDaemon.java
  - web/src/main/java/org/openmrs/web/OpenmrsBindingInitializer.java
  - web/src/main/java/org/openmrs/web/filter/OpenmrsFilter.java
  - web/src/main/java/org/openmrs/web/filter/OpenSessionInViewFilter.java
  - web/src/main/java/org/openmrs/web/filter/GZIPFilter.java
  - web/src/main/java/org/openmrs/web/filter/CookieClearingFilter.java
  - web/src/main/java/org/openmrs/web/controller/PseudoStaticContentController.java
generated_by: catalogify/0.10.1
open_questions:
  - "Which legacy XML definitions remain in openmrs-servlet.xml versus Java-based WebConfig?"
---

# Responsibilities

`Listener` is the Jakarta `ServletContextListener` and `HttpSessionListener` that loads runtime properties, starts Spring's `WebApplicationContext`, calls `Context.startup()`, and triggers web-layer module startup (`WebModuleUtil`). `WebConfig` configures Spring MVC (`@EnableWebMvc`), view resolvers (`InternalResourceViewResolver`, `ContentNegotiatingViewResolver`), Jackson/XStream converters, and `OpenmrsBindingInitializer`. Per-request filters (`OpenmrsFilter`, `OpenSessionInViewFilter`, `GZIPFilter`, `CookieClearingFilter`) manage `Context.openSession()`/`closeSession()`, Hibernate session-in-view, and response compression.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Listener.contextInitialized(ServletContextEvent event)` | Container startup hook that initializes runtime properties, Spring context, and OpenMRS API. |
| `Listener.startOpenmrs(ServletContext servletContext)` | Starts `Context` and loads bundled/installed modules. |
| `Listener.isOpenmrsStarted()` | Reports whether OpenMRS core startup completed without error. |
| `Listener.runtimePropertiesFound()` | Indicates whether a runtime properties file was located at startup. |
| `WebConfig.jspViewResolver()` | Configures JSP view resolution under `/WEB-INF/view/`, normalizing leading slashes. |
| `WebConfig.configureBindingInitializer(...)` | Registers `OpenmrsBindingInitializer` custom property editors globally. |
| `DispatcherServlet` | Custom Spring `DispatcherServlet` integrated with `WebModuleUtil` for module controller reloading. |
| `OpenmrsFilter` | Opens and closes `Context` session and binds `UserContext` per HTTP request. |

# Dependencies

- Calls [API Context and Daemon](../modules/api-context.md) (`Context.startup()`, `Context.openSession()`, `Context.closeSession()`) and [Web Module Integration](../modules/web-modules.md) (`WebModuleUtil`).
- Coordinates with [Web Startup, Initialization, and Update Filters](../modules/web-filters.md): `Listener` sets flags (`runtimePropertiesFound`, `setupNeeded`, `errorAtStartup`) that gate `InitializationFilter`, `UpdateFilter`, and `StartupErrorFilter`.
- Complements [Spring and Hibernate Configuration](../operations/spring-hibernate-config.md) (`openmrs-servlet.xml`).

# Gotchas

- `WebConfig.jspViewResolver()` explicitly strips a leading `/` from view names (e.g., `/portlets/login`) because Jetty 12 rejects double-slash paths such as `/WEB-INF/view//portlets/login.jsp`.
- `Listener` parses XML configuration using a hardened `DocumentBuilderFactory` that disallows loading remote DTDs/entities (`b42378593`, `#5385`).
- `OpenmrsFilter` must open and close the API session around HTTP requests so `Context.getUserContext()` has an active session.

# Citations

1. `b42378593` (`#5385`) — Configured `DocumentBuilderFactory` in `Listener` to disallow loading remote data.
2. `fb43aba18` — Added startup performance monitoring logs to `Listener`.
