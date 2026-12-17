---
type: Pipeline
title: CI Pipelines
description: GitHub Actions test matrix (Ruby 3.3-4.0 x PostgreSQL/MySQL/SQLite) and linters (RuboCop, Stylelint, bundler-audit).
tags: [ci, github-actions, testing, rubocop, stylelint]
timestamp: 2026-08-27T23:36:01+00:00
source_files:
  - .github/workflows/tests.yml
  - .github/workflows/linters.yml
generated_by: catalogify/0.10.1
open_questions:
  - "Are system tests in tests.yml run against sqlite3 only, or are they expected to pass on PostgreSQL and MySQL as well?"
---

# Responsibilities

`.github/workflows/tests.yml` runs the full Rails test suite (`bin/rails test`), the Bazaar non-ASCII `ISO8859-1` test, and `bin/rails test:autoload` across a matrix of Ruby `3.3`, `3.4`, `4.0` and databases `postgresql` (Postgres 14), `mysql2` (MySQL 8.4), and `sqlite3`, plus a separate `system-tests` job. `.github/workflows/linters.yml` enforces Ruby style (`bundle exec rubocop --parallel`), CSS/SCSS style (`npx stylelint "app/assets/stylesheets/**/*.css"`), and gem vulnerability checks (`bundle exec bundle audit check --update`).

# Dependencies

* **Tests**: [Database Schema and Migrations](../data/database-schema-and-migrations.md) (validates migrations across all three DB engines), [SCM Integration](../modules/scm-integration.md) (Bazaar non-ASCII test).

# Gotchas

* **Parallel tests disabled in CI**: Parallel test execution was disabled in GitHub Actions to stabilize CI runs (`c31c52e3a`).
* **Ruby 3.2 dropped, Ruby 4.0 added**: Support for Ruby 3.2 was dropped (`62ae2e66e`) after Ruby 4.0 support was added (`3d1610ee5`).

# Citations

1. `c31c52e3a` — Stabilize GitHub CI by disabling parallel tests (#44181, #44116).
2. `62ae2e66e` — Drop support for Ruby 3.2 (#44359).
3. `3d1610ee5` — Ruby 4.0 support (#43650).
