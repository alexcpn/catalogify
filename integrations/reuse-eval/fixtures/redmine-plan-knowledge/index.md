---
okf_version: "0.1"
---

# Redmine Knowledge Catalog

# Architecture

* [Architecture Overview](architecture/overview.md) - High-level architecture of the Redmine Rails monolith and how its layers connect.
* [Feature Wiring Across Layers](architecture/feature-wiring.md) - End-to-end guide showing how a Redmine feature is wired across `db/migrate/`, `app/`, `lib/redmine/`, and `config/`.

# Modules

* [modules/](modules/) - Core `lib/redmine/` framework subsystems, cross-cutting controller/helper base layers, and shared utilities.

# APIs & Domain Verticals

* [apis/](apis/) - Domain verticals spanning `app/models/`, `app/controllers/`, `app/helpers/`, `app/views/`, and `app/jobs/`.

# Data

* [data/](data/) - ActiveRecord data models, STI hierarchies, and `db/migrate/` schema evolution.

# Operations

* [operations/](operations/) - Rails boot/configuration, routing/settings, and GitHub Actions CI pipelines.
