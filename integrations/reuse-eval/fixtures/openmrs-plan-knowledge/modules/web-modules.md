---
type: Module
title: Web Module Integration
description: Loads and unloads module servlets, servlet filters, JSPs, static resources, and Spring WebApplicationContext refreshes for OpenMRS .omod modules.
tags:
  - web
  - modules
  - omod
  - servlets
timestamp: 2026-09-03T16:31:56-04:00
source_files:
  - web/src/main/java/org/openmrs/module/web/WebModuleUtil.java
  - web/src/main/java/org/openmrs/module/web/ModuleServlet.java
  - web/src/main/java/org/openmrs/module/web/ModuleResourcesServlet.java
  - web/src/main/java/org/openmrs/module/web/OpenmrsJspServlet.java
  - web/src/main/java/org/openmrs/module/web/filter/ModuleFilter.java
  - web/src/main/java/org/openmrs/module/web/filter/ModuleFilterChain.java
generated_by: catalogify/0.10.1
open_questions:
  - "When delayContextRefresh is true during batch module startup, what triggers the final refreshWAC() call if a module fails mid-batch?"
---

# Responsibilities

`WebModuleUtil` manages the web-layer lifecycle of OpenMRS `.omod` modules inside the running servlet container. On module start/stop, it expands web resources, registers and tears down module-declared servlets (`ModuleServlet`), servlet filters (`ModuleFilter` / `ModuleFilterChain`), and custom JSP compilation (`OpenmrsJspServlet`), and refreshes Spring's `XmlWebApplicationContext` (`refreshWAC`) and `DispatcherServlet` handler mappings.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `WebModuleUtil.startModule(Module mod, ServletContext servletContext, boolean delayContextRefresh)` | Starts a module's web artifacts and optionally refreshes the `WebApplicationContext`. |
| `WebModuleUtil.stopModule(Module mod, ServletContext servletContext)` | Unloads a module's servlets, filters, and web context. |
| `WebModuleUtil.loadServlets(Module mod, ServletContext servletContext)` | Instantiates and registers servlets declared in `config.xml`. |
| `WebModuleUtil.loadFilters(Module module, ServletContext servletContext)` | Registers module servlet filters and mappings. |
| `WebModuleUtil.getFiltersForRequest(ServletRequest request)` | Resolves active `ModuleFilter`s matching an incoming request. |
| `WebModuleUtil.refreshWAC(ServletContext servletContext, boolean isOpenmrsStartup, Module module)` | Refreshes Spring's `XmlWebApplicationContext` when modules are started or stopped. |
| `ModuleServlet` | Dispatches requests to module-registered servlets. |
| `ModuleResourcesServlet` | Serves static resources bundled inside `.omod` archives. |

# Dependencies

- Invoked at startup and shutdown by [Web Lifecycle and Spring MVC](../modules/web-lifecycle.md) (`Listener`, `DispatcherServlet`).
- Coordinates with core `ModuleFactory` and `Context` in [API Context and Daemon](../modules/api-context.md).

# Gotchas

- Refreshing the `XmlWebApplicationContext` (`refreshWAC`) on every individual module start is expensive; `startModule(..., delayContextRefresh)` batches refreshes during initial startup so Spring only refreshes once after all modules load (`fb43aba18`).
- Expanding `.omod` web resources must guard against zip-slip path traversal (`6b392f6ed`) and disallow remote XML entity resolution (`b42378593`, `#5385`).

# Citations

1. `6b392f6ed` — Improved zip-slip path traversal protection in `WebModuleUtil`.
2. `b42378593` (`#5385`) — Configured `DocumentBuilderFactory` to disallow loading remote data.
3. `fb43aba18` — Added startup performance logging in `WebModuleUtil`.
