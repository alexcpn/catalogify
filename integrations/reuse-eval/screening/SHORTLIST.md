# Planning-benchmark screening (2026-12-17)

Model training cutoff: June 2026 for current Claude models (Sonnet 5.5, Haiku 5.5), so only changes
merged and opened on or after 2026-07-01 qualify.

Rule (`screen_tasks.py <repo> 2026-07-01 merge|key`; no model, no network):
- unit = a GitHub merge, or all commits sharing an issue key
- 8–80 changed source files (tests, docs, translations, build files excluded), in 3 or more subsystems
- subject is not a bump, refactor, cleanup, port, revert or translation
- hidden file = name absent from the change's message and from the repo's docs, outside the entry
  directory, and its directory co-changed with the entry directory at least 3 times before the change

Repos screened: none has AGENTS.md or CLAUDE.md. Docs corpus: Redmine 8k chars, OpenMRS 73k,
DSpace 188k, OFBiz 287k.

## Shortlist

| Repo | Change | Base | Src files | Subsystems | Hidden |
|---|---|---|---:|---:|---:|
| Redmine | #12197 user avatars as attachments | `bf6dc70972` | 12 | 7 | 7 |
| Redmine | #44581 members page for users who see the Members box | `c402ff1fa1` | 9 | 4 | 4 |
| Redmine | #44424 "Export issues" / "Export time entries" permissions | `b08f2c0756` | 14 | 5 | 2 |
| OpenMRS | PR #6825 user security state store, login lockout moved into it | `d30ecfef18` | 14 | 6 | 9 |
| OpenMRS | PR #6598 (TRUNK-6707) full caching for global properties | `85e659a151` | 12 | 4 | 6 |
| OpenMRS | PR #6668 (TRUNK-6802) hasPermission with module-provided rules | `0340ada6bd` | 40 | 5 | 5 |
| OpenMRS | PR #6544 (TRUNK-6799) Spring Security, legacy auth context (stretch: 98 files) | `c49ffef465` | 57 | 11 | 4 |

Base is the parent of the oldest commit in the unit. Redmine units span several commits (#12197: Oct 20 – Nov 19).

## Dropped, and why
- DSpace: every qualifying unit is a DSpace-CRIS port. The code existed publicly in the 4Science fork
  before the cutoff, so a model may have seen it.
- OFBiz: post-cutoff qualifying units are removals and mechanical sweeps (widget XML, getJs, JMS engine),
  not features to plan.
- Redmine #43484, #43355: patches attached to the redmine.org issue before the cutoff. #43209: issue not
  public. #44425, #44739: mechanical (help pages in every locale; datepicker swap).
- OpenMRS PR #6219 (TRUNK-6662): opened 2026-06-22, before the cutoff. TRUNK-6859, #6831: sweeps/refactors.

## Caveats
- The change's own commit message stands in for the request here; trials should use the issue text
  (redmine.org issue, OpenMRS Jira ticket) instead.
- Redmine #12197's issue dates from 2012 and avatar plugins existed long before; the upstream design is
  new, but the general approach is not.
- The OpenMRS subsystem labels are coarse (package-level under `api/`).
