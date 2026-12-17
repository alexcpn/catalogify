# How catalogify works

## The four ideas

### 1. Architecture without the deep dive

The catalog describes high level architecture, service boundaries, key interfaces,
data and dependencies — enough for the agent to decide where to look, not
enough to replace the source. Searching the source stays with the agent's own
tools, such as [ripgrep](https://github.com/burntsushi/ripgrep) and git grep.

This matters on large repos and monorepos with hundreds of microservices. Bounded inventories
and history keeps the context size manageable. Full source scans, AST parse trees and the like
exhaust even the largest context sizes.

In a recorded Apache Airflow run, **1.8 million lines of code** produced 17
concepts totalling about **9,700 tokens**. That was a coarse overview, not
exhaustive coverage — a catalog covering hundreds of services will be larger, 
but would still fit into the model context.

### 2. A wiki with a DB like transaction log 

All wikis go stale. This one does too, unless there is an automated pipeline that updates 
with every commit. However even without a pipeline, this wiki freshness or staleness is clearly 
known. It keeps a transaction log with the commit SHA of the update. Comparing with the HEAD, an Agent can easily
understand whether the wiki needs update, and it can do so with the git diffs.

OKF keeps knowledge in ordinary Markdown with YAML frontmatter, concept links
and indexes. You can browse it on GitHub, review its diffs and commit it beside
the source.

Each concept lists its `source_files`; the bundle's `log.md`
records the repository commit each update covered:

```markdown
## 2026-10-06
Commit: `<repository-sha>`
* **Update**: Refreshed the payment service for the retry behavior change.
```

When you ask for an update, the agent compares that SHA with `HEAD`, diffs the
commits between them, and maps changed paths to concepts. Renames update source
mappings; removed components become deprecated; significant new code becomes a
candidate for a new concept. A rewritten history triggers a full re-scan instead
of trusting the old commit range.

The wiki is treated like code: versioned, diffable, checkpointed. The log is a
checkpoint for incremental review, not proof that every sentence is current —
uncommitted edits aren't in the diff. Invoke the update workflow after code
changes, before you lean on the catalog.

Human answers from the **clarify** workflow carry protection markers; updates
preserve them. Changes to your `GUIDANCE.md` re-check the whole catalog against
the new guidance, even when the code commit is unchanged.

### 3. Implicit knowledge from commit history

Code is the source of truth for what the system *does*. Commit history records
what the team *learned*: a retry that corrupted data, a migration that had to
be reverted, a race fixed years before the current maintainers arrived. Those
lessons rarely survive in comments, ADRs or the heads of people who left.

`catalogify history` surfaces risk-related commits, issue-closing messages and
`Fixes:` trailers — with body excerpts and the files each commit touched. The
agent investigates that evidence, follows relevant reverts back to the change
they undid, and writes supported lessons with commit citations. `cochange`
surfaces paths that repeatedly change together, hinting at relationships no
import graph shows.

Historical behavior may have changed again. The agent reconciles each lesson
with current code and leaves unresolved questions explicit rather than
guessing. Git can only supply reasoning somebody recorded; the clarify workflow
captures what still needs a human.

### 4. Deterministic verification

The agent writes the prose; `catalogify verify` checks the claims — no LLM in
the loop. In Python and plain git commands it resolves backtick-quoted commit
SHAs and confirms they touched the concept's declared source files, rejects
citations to commits that only changed tests, `git grep`s unambiguous interface
names from concept tables in tracked non-test source, and flags source paths
that aren't in git at all. Findings fail the command (`--strict` makes notes
fail too). `catalogify validate` separately enforces OKF structure, links and
log format.

This catches concrete classes of hallucination — invented SHAs, citations to
unrelated fixes, test-only evidence for production gotchas, names that don't
exist in the code. It does not prove the prose correctly interprets the
evidence, or that the catalog covers everything. Current behavior is grounded
in source; historical lessons cite commits; human clarifications are recorded
separately. A passing check still needs review.
## The workflows

These workflows run through the agent skill or the Spec Kit extension. Ask your
agent in plain language with the skill, or use the [Spec Kit extension commands](install.md#spec-kit-extension).
The meta workflow spans several repos, so it is skill-only:

| Workflow | What it does |
| -------- | ------------ |
| **generate** | Inventory scan, git-history mining, concept plan, concept documents, `index.md` files, `log.md`, validation. |
| **update** | Diffs since the last logged commit; refreshes only stale concepts, deprecates orphans, adds new ones, preserves human curation. |
| **clarify** | Asks you about the `open_questions` the other workflows parked, then folds the answers in as cited, curation-protected knowledge. |
| **validate** | OKF §9 conformance check plus a quality spot-check. |
| **meta** | One routing index over several repos' bundles: their units, and the edges inside and between them. See [A meta repo over several repos](meta-repo.md). |
## What you get

The generated catalog lives in `knowledge/` by default, ready to commit next
to the code:

```
knowledge/
├── index.md            # okf_version: "0.1" + directory of everything
├── log.md              # dated history, each block records a commit SHA
├── README.md           # front door for humans browsing the repo
├── GUIDANCE.md         # optional, yours: steers the agent (see configuration.md)
├── architecture/
│   └── overview.md     # type: Reference — the "start here" concept
├── services/…          # type: Service
├── modules/…           # type: Module
├── apis/…              # type: API Endpoint / API Resource
├── data/…              # type: Data Model / Database Table
└── operations/…        # type: Pipeline / Configuration / Playbook
```

On a monorepo, raise `OKF_INVENTORY_CAP` above its default of 150. Raw churn
skews toward generated files and build config, so invest in the `exclude` list.

The `okf.detail` setting defaults to `default`, preserving existing output.
`detailed` asks for deeper interfaces, dependencies, history, gotchas, open
questions, and explanatory prose without changing which concepts are selected.
An explicit `detail: detailed` request in your agent prompt or Spec Kit command
overrides the config for that run without editing it.
## What a concept looks like

```markdown
---
type: Module
title: Container Manager (cm)
description: Owns cgroup hierarchy, CPU/memory/device allocation, and the
  on-disk checkpoints that let those allocations survive a kubelet restart.
tags: [cgroups, cpumanager, checkpoint, qos]
source_files: [pkg/kubelet/cm]
open_questions:
  - "After the V2→V3 migration fix was reverted, is the V3→V2 hybrid-state
     hazard still live, or was it addressed another way?"
---

# Gotchas

Checkpoint format changes are the highest-risk edit in this module, and the
hazard is the fallback path. When a V3 checkpoint has an invalid checksum,
restore falls back to V2, but the V3 fields already read stay in the struct,
producing a hybrid of V2 and V3 data (`83f1cae9656`, reverted by
`76100602564`).
```

That gotcha is not in a comment, a docstring, or an ADR. It was recovered from
the commit log by following a revert back to the commit it reverted.

`source_files` maps the concept to code, which is what makes incremental
updates possible. `open_questions` is where uncertainty goes instead of into
prose. Both are producer extension fields permitted by OKF §4.1.
## Working with human knowledge

The workflow asks the agent to put uncertainty in `open_questions`, then use
**clarify** to capture your answers. Updates preserve those answers and other
human curation. Removed code leads to deprecated concepts rather than deleted
pages, keeping existing links and historical context available.

Generation and updates write inside the bundle directory. The agent is
instructed to describe configuration shapes without copying secret values;
the validator also scans for possible secrets. These are workflow safeguards
and checks, not a guarantee that generated documentation needs no review.
