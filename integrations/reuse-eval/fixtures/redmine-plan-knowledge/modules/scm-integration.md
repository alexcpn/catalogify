---
type: Module
title: SCM Integration
description: Abstracts Subversion, Git, Mercurial, Bazaar, CVS, and Filesystem repositories behind Repository.
tags: [lib, scm, repository, changeset]
timestamp: 2026-07-27T22:48:11+00:00
source_files:
  - lib/redmine/scm/base.rb
  - app/models/repository.rb
  - app/models/changeset.rb
  - app/models/change.rb
  - app/controllers/repositories_controller.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Which SCM adapters are actively tested in CI beyond Bazaar's non-ASCII test, and are any legacy adapters slated for removal?"
---

# Responsibilities

`Redmine::Scm::Base` maintains the registry of supported SCM adapter names (`Subversion`, `Mercurial`, `Cvs`, `Bazaar`, `Git`, `Filesystem`), populated during `Redmine::Preparation.prepare`. `Repository` (STI base class) connects projects to local/remote repositories, fetches `Changeset` and `Change` records into the database, and links commit messages to issues via `Setting.commit_update_keywords`. `RepositoriesController` serves repository browsing, diffs, annotations, and revisions.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Redmine::Scm::Base.all` | Returns all registered SCM adapter names. |
| `Redmine::Scm::Base.add` | Registers an SCM adapter name. |
| `Redmine::Scm::Base.delete` | Unregisters an SCM adapter name. |
| `Repository` | STI base model for project-attached SCM repositories. |
| `Changeset` | Persisted commit metadata, author mapping, and issue-reference parser. |
| `RepositoriesController` | Serves browse, diff, entry, annotate, and revision views. |

# Dependencies

* **Populated by**: [Preparation, Plugins, Hooks, and Themes](redmine-preparation-and-plugins.md) (`Redmine::Preparation.prepare`).
* **Controlled by**: [Routing and Settings](../operations/routing-and-settings.md) (`Setting.enabled_scm` gates project menu visibility and repository creation).
* **Links to**: [Issues and Workflows](../apis/issues-and-workflows.md) (commit keywords update issue status/notes and log time).

# Gotchas

* **Reload safety**: `Redmine::Scm::Base` registry handling had to be guarded so `reload!` in Rails console does not raise `RuntimeError` (`61e223f69`).
* **Locale sensitivity in Bazaar**: Non-ASCII paths in Bazaar repositories require `ISO8859-1` locale testing in CI (`.github/workflows/tests.yml`).

# Citations

1. `61e223f69` — Fix RuntimeError on `reload!` in the Rails console (#38155).
