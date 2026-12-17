---
type: API Resource
title: Users, Authentication, and OAuth2
description: User accounts, principals/groups, LDAP auth sources, 2FA login, and Doorkeeper OAuth2 provider.
tags: [users, auth, ldap, twofa, oauth2, doorkeeper]
timestamp: 2026-09-06T04:53:54+00:00
source_files:
  - app/models/user.rb
  - app/models/principal.rb
  - app/models/group.rb
  - app/models/token.rb
  - app/models/auth_source.rb
  - app/controllers/account_controller.rb
  - app/controllers/users_controller.rb
  - app/controllers/oauth2_applications_controller.rb
generated_by: catalogify/0.10.1
open_questions:
  - "Are Doorkeeper OAuth2 access tokens scoped identically to Redmine REST API keys for every controller action?"
---

# Responsibilities

`Principal` is the STI base class for `User`, `AnonymousUser`, and `Group` (`GroupBuiltin`, `GroupAnonymous`, `GroupNonMember`). `User` manages salted password hashing, `Token` records (API keys, autologin, recovery), `EmailAddress`, and external `AuthSource` (`AuthSourceLdap`) authentication. `AccountController` handles login, registration, activation, password recovery, and 2FA verification; `UsersController` manages admin user CRUD; and `Oauth2ApplicationsController` wraps Doorkeeper OAuth2 application management.

# Interfaces

| Symbol | Purpose |
| --- | --- |
| `User.try_to_login` | Authenticates a user by login/password or `AuthSource` and updates last login. |
| `User.try_to_autologin` | Authenticates a user from a valid autologin `Token`. |
| `User#name` | Formats display name according to `User.name_formatter`. |
| `AccountController#login` | Authenticates credentials and initiates 2FA or user session. |
| `AccountController#lost_password` | Issues password recovery tokens and sends security notifications. |
| `AccountController#twofa` | Verifies second-factor authentication codes during login. |
| `Oauth2ApplicationsController` | Admin/user management of Doorkeeper OAuth2 client applications. |

# Dependencies

* **Framework**: [Access Control, Menus, Sudo Mode, and 2FA](../modules/access-control-and-menus.md), [ApplicationController and Base Helpers](../modules/application-controller-and-helpers.md).
* **Configuration**: [Rails Configuration and Initializers](../operations/rails-configuration-and-initializers.md) (`config/initializers/30-redmine.rb` configures Doorkeeper scopes, PKCE, and sudo mode).
* **Notifications**: [Webhooks and Notifications](webhooks-and-notifications.md) (`Mailer` security notifications).

# Gotchas

* **Thread/request isolation of `User.current`**: Redmine uses `RequestStore` so `User.current` never leaks across request boundaries (`a599442d0`).
* **Token invalidation on credential change**: Changing a user's password or email must invalidate existing security tokens (`2eb95f41b`) and trigger security notifications (`5d70fce6c`).
* **Lost password when 2FA setup is required**: Admins must still be able to reach the lost-password page even when 2FA setup is enforced (`cb18af2df`).
* **Cache-Control on registration**: `AccountController#register` sets `Cache-Control: no-store` to prevent caching sensitive registration forms (`283a7ed07`).

# Citations

1. `a599442d0` — Introduce `request_store` to prevent `User.current` leaking across requests (#16685).
2. `2eb95f41b` — Invalidate security tokens on password or email changes (#17717).
3. `5d70fce6c` — Security notifications when password or email address is changed (#21421).
4. `cb18af2df` — Allow reaching lost password page when 2FA setup is required (#44360).
5. `283a7ed07` — Mark `accounts#register` with `Cache-Control: no-store` (#42998).
