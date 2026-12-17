# Configuration and steering

## Configuration

Everything works with no config. To change the bundle directory, resource URI
base, excludes, type mappings, layout, detail mode, or the clarify question
budget, copy the annotated template into your repo root:

```bash
cp ~/.claude/skills/catalogify/okf-config.template.yml .okf-config.yml
```

The agent passes this config to its tools automatically once the file exists.
The inventory and validation tools both honor its `exclude` list.
## Steering a bundle

catalogify picks what to document from generic signals: entry points, schemas,
churn, co-change. It can't know your domain terms, which subsystems you care
about, or that every service in your shop needs an ownership section. Two
things fill that gap, and both are optional.

**`GUIDANCE.md` in the bundle directory** (`knowledge/GUIDANCE.md` by default).
Plain markdown, written by you, read by the agent before every generate, update
and clarify run. Use it for vocabulary, audience, what to cover or skip, extra
concept types or layout directories, extra sections per type, and read-only
checks such as "list every `// INVARIANT:` comment". It is not a concept, and
the agent never edits it. When it changes, the next update re-checks every
concept against it, filling gaps without rewriting curated text. Each `log.md`
block records which version was used (`Guidance:` plus the first 12 hex digits
of its SHA-256). A starting point ships with the skill as
`examples/GUIDANCE.md`:

```markdown
## Vocabulary
- Say **tenant**, not customer. A tenant owns one or more workspaces.

## Sections per type
- Every `Service` has a `# Configuration` section: the environment variables
  it reads (names and shape only, no values).

## Coverage
- Skip `tools/migrate-v1/`: one-off code, kept only for audit.
```
