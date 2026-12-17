# Modules

* [API Context and Daemon](api-context.md) - Provides the static Context service locator, ServiceContext registry, thread-local UserContext, and Daemon privileged execution for OpenMRS Core.
* [Security and Authorization](security-authorization.md) - Enforces @Authorized method-level privileges via AOP, resolves inherited role closures, and handles authentication and password encoding in OpenMRS Core.
* [AOP Advice and Hibernate Interceptors](aop-interceptors.md) - Configures Spring AOP advisors (authorization, logging, required data, caching, transactions) and Hibernate entity interceptors for auditing and immutability.
* [Caching Layer](caching.md) - Configures Infinispan as OpenMRS Core's Spring CacheManager and provides RolePrivilegeCache for flattened role-privilege resolution.
* [Hibernate Persistence and Base DAOs](hibernate-persistence.md) - Wraps Hibernate SessionFactory in DbSessionFactory/DbSession and provides generic CRUD and search base classes for all Hibernate DAOs.
* [Liquibase Migration Engine](liquibase-migrations.md) - Discovers versioned Liquibase changelogs and executes schema and core-data migrations programmatically via DatabaseUpdater.
* [Web Lifecycle and Spring MVC](web-lifecycle.md) - Bootstraps OpenMRS inside a Jakarta Servlet container via Listener, configures Spring MVC in WebConfig/DispatcherServlet, and manages request/session filters.
* [Web Startup, Initialization, and Update Filters](web-filters.md) - Intercepts incoming HTTP requests during first-time setup, database schema updates, or startup failures using Velocity-rendered wizard flows.
* [Web Module Integration](web-modules.md) - Loads and unloads module servlets, servlet filters, JSPs, static resources, and Spring WebApplicationContext refreshes for OpenMRS .omod modules.
