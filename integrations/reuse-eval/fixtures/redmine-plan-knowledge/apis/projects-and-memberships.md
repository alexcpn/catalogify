---
type: API Resource
title: Projects and Memberships
description: Project hierarchy, enabled modules, role-based memberships, and async project destruction.
tags: [projects, members, roles, permissions, jobs]
timestamp: 2026-09-12T11:53:39+00:00
source_files:
  - app/models/project.rb
  - app/models/member.rb
  - app/models/member_role.rb
  - app/models/role.rb
  - app/models/enabled_module.rb
  - app/controllers/projects_controller.rb
  - app/controllers/members_controller.rb
  - app/helpers/projects_helper.rb
  - app/jobs/destroy_project_job.rb
generated_by: catalogify/0.10.1
open_questions:
  - "When DestroyProjectJob fails partway through deleting a large project hierarchy, is the project left in a partially deleted state or rolled back?"
---

# Responsibilities

`Project` represents a hierarchical container (nested set) that scopes issues, time entries, repositories, wikis, versions, and boards. `EnabledModule` controls which `AccessControl` project modules are active on a project, while `Member` and `MemberRole` bind `Principal` (`User` or `Group`) to `Role` permissions (including inherited roles from groups or parent projects). `ProjectsController` and `MembersController` manage project lifecycle, settings tabs, and membership pagination, offloading cascading deletion to `DestroyProjectJob` / `DestroyProjectsJob`.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `Project.visible_condition` | Returns SQL condition for projects visible to a user. |
| `Project.allowed_to_condition` | Returns SQL condition for projects where a user holds a given permission. |
| `Project#principals` | Returns active member users and groups for the project. |
| `Project#activities` | Returns effective `TimeEntryActivity` records (project overrides or system defaults). |
| `ProjectsController#index` | Lists/exports visible projects via `ProjectQuery`. |
| `ProjectsController#settings` | Renders tabbed project settings (info, modules, members, versions, etc.). |
| `ProjectsController#destroy` | Schedules or executes project deletion (`DestroyProjectJob`). |
| `DestroyProjectJob#perform` | Deletes a project asynchronously in the background. |

# Dependencies

* **Permissions & Menus**: [Access Control, Menus, Sudo Mode, and 2FA](../modules/access-control-and-menus.md) (`AccessControl.available_project_modules`).
* **Base & Queries**: [ApplicationController and Base Helpers](../modules/application-controller-and-helpers.md), [Queries and Reports](queries-and-reports.md) (`ProjectQuery`, `ProjectAdminQuery`).
* **Time Tracking**: [Time Tracking and Enumerations](timelog-and-enumerations.md) (parent-project time propagation `200842ba5`).

# Gotchas

* **Large member lists require pagination**: Rendering all members unpaginated on project settings/members pages caused performance issues, leading to pagination in `MembersController` (`f5fda3fdd`).
* **Subproject time tracking propagation**: Time tracking settings and queries propagate to parent projects (`200842ba5`).

# Citations

1. `f5fda3fdd` — Add pagination to the project members management list (#43355).
2. `200842ba5` — Propagates time tracking to the parent project (#433).
