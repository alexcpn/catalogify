# catalogify

**Write down what your developers know about the codebase, so your coding agents can use it too.**

[![PyPI](https://img.shields.io/pypi/v/catalogify)](https://pypi.org/project/catalogify/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![SkillSpector 2.12.0: SAFE 0/100, 22/22 checks passed, 2026-11-05](https://img.shields.io/static/v1?label=SkillSpector%202.12.0&message=SAFE%200%2F100%20%C2%B7%2022%2F22%20checks%20passed%20%C2%B7%202026-11-05&color=brightgreen)](https://github.com/NVIDIA/SkillSpector)
[![Snyk Agent Scan 0.6.10: no risks, 2026-11-05](https://img.shields.io/static/v1?label=Snyk%20Agent%20Scan%200.6.10&message=no%20risks%20%C2%B7%202026-11-05&color=brightgreen)](https://labs.snyk.io/experiments/skill-scan/)

![catalogify verify catching unsupported claims](https://raw.githubusercontent.com/alexcpn/catalogify/main/docs/verify-demo.gif)

<sub>Verify on the published Online Boutique catalog, then again after two typical agent mistakes
were added by hand: a gotcha citing a commit that never touched the service, and a gotcha
citing nothing.</sub>

Coding agents read code well. What they can't get from the source is what the developers
know: which service owns a behaviour, how the parts fit together, and which change broke
production last year and why the fix looks odd. On a large, old codebase that lives in
people's heads and in commit messages.

catalogify has your agent write it down, in the repo, as short Markdown pages, one per
service or module. Every claim cites the files or commits it came from, and
`catalogify verify` checks those citations against git, with no LLM involved. The catalog
records the commit it was built at, so you can see when it's stale and refresh only what
changed.

## Try it

```bash
uv tool install catalogify
catalogify install          # copies the skill into Claude Code, Codex, Cursor and others
```

Restart your agent, open the repository, and ask:

```text
Use catalogify to generate a knowledge catalog for this repo, then verify it.
```

That writes `knowledge/`. Commit it next to the code. Cursor plugin, Spec Kit extension,
upgrades and unreleased versions: [install guide](https://github.com/alexcpn/catalogify/blob/main/docs/install.md).

## What it finds that grep doesn't

A page from a catalog of Kubernetes' kubelet:

```markdown
---
type: Module
title: Container Manager (cm)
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

That gotcha isn't in a comment, a docstring or a design doc. The agent found it by
following a revert in the commit log back to the change it undid. `catalogify history`
flags those commits (reverts, races, issue-closing fixes, `Fixes:` trailers), and
`verify` fails any gotcha whose cited commit doesn't exist or never touched the code the
page describes. What git can't settle goes into `open_questions`, and the clarify workflow
asks a developer.

## Does it help?

Measured by giving agents the same planning task with and without a catalog, and grading
the plans against what upstream actually changed. Every run is written up, with its
caveats, in [EXPERIMENTS.md](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md).

| Repository and task | What the agent can get without a catalog | Result, with catalog vs without |
|---|---|---|
| mitmproxy: make the TCP timeout an option ([§13c](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13c-run-7--a-repository-that-doesnt-document-its-procedures), [§13e](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13e-run-9--catalog-code-graph-or-grep-alone)) | Little: the repo doesn't document that a generated web file must be regenerated | Complete plans 13/13 vs 10/13, then 13/13 vs 11/13 |
| Airflow: an Execution API change across 16 files ([§13a](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13a-run-5--does-a-bundle-make-an-implementation-plan-cheaper-or-better), [§13e](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13e-run-9--catalog-code-graph-or-grep-alone)) | Airflow's own AGENTS.md describes the procedure | Plan scores 0.79 vs 0.76, then 0.79 vs 0.75: noise. Input tokens the same in one run, 25% fewer in the other |
| Airflow: a metrics feature and a "why" question ([§13](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13-run-4--airflow-metrics-clients-and-whether-the-bundle-helps)) | One grep and one `git log` | Both 1.00; more turns with the catalog |
| Redmine and OpenMRS: features merged after the model's training cutoff ([§13f](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13f-run-10--old-thinly-documented-repositories-and-what-the-model-already-knows)) | The model's memory: with no code at all it scored 0.4–1.0 | 0.48 vs 0.48 and 0.67 vs 0.79 |

So far a catalog has helped in one kind of case: a repository that hides part of how a
change is made and doesn't write it down. Where the repo's docs, a grep or the model's
memory already cover it, it made no difference to plan quality. All of these are public
projects a model may have read in training. Private code that no model has seen is what
catalogify is for, and it hasn't been measured yet.

Agents were Claude Haiku 5.5 or Sonnet 5.5 in Claude Code, and Gemini 4 Hydrogen in the
Antigravity CLI for the last row, with 2 to 13 attempts per arm.

The checker has its own record. The first Online Boutique catalog passed structural
validation, and `verify` still found 17 unsupported claims, nine of them gotchas with no
commit behind them. With the verify-and-fix workflow the next run had none.

## What a run costs

A recorded generate run took 3 to 8 minutes and about 90k to 165k tokens of new input
(fresh input, or cache writes where the agent reports those instead). The rest is cached
context re-sent on every turn: totals including cache reads were 1M to 3.5M tokens. On Apache Airflow, about 1.8 million lines, the catalog came to 17 pages and
roughly 9,700 tokens, small enough for an agent to read before it starts searching.
[Recorded examples](https://github.com/alexcpn/catalogify/blob/main/docs/examples.md).

## How it differs

- **Citations are checked, not trusted.** A hand-written AGENTS.md or a generated wiki is
  prose. Here every commit and file a page cites is resolved against git by
  `catalogify verify`, deterministically.
- **It reads history, not only code.** Reverts, hotfixes and what changes together come
  from `git log`. A code graph shows what calls what; it can't show that a fix was undone.
  In one comparison agents given a code graph made about one graph query each and then
  searched like everyone else ([§13e](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md#13e-run-9--catalog-code-graph-or-grep-alone)).
- **It stays in your repo.** Plain Markdown with YAML frontmatter, reviewed in pull
  requests, with a log of the commit each update covered. Nothing is hosted.

## Documentation

- [How it works](https://github.com/alexcpn/catalogify/blob/main/docs/how-it-works.md): the four ideas, the workflows, what a catalog contains
- [Install and run](https://github.com/alexcpn/catalogify/blob/main/docs/install.md): the skill, the Cursor plugin, the Spec Kit extension, upgrades
- [Configuration and steering](https://github.com/alexcpn/catalogify/blob/main/docs/configuration.md): `.okf-config.yml` and `GUIDANCE.md`
- [A meta repo over several repos](https://github.com/alexcpn/catalogify/blob/main/docs/meta-repo.md)
- [CLI reference](https://github.com/alexcpn/catalogify/blob/main/docs/cli.md): the commands the agent calls
- [Recorded examples](https://github.com/alexcpn/catalogify/blob/main/docs/examples.md) and [every run](https://github.com/alexcpn/catalogify/blob/main/EXPERIMENTS.md)

The catalog is an [Open Knowledge Format](https://github.com/GoogleCloudPlatform/open-knowledge-format)
(OKF v0.1) bundle. Your agent does the writing; the CLI only collects facts and checks claims.

## License

MIT
