# A meta repo over several repos


One bundle documents one repo. A system spread over many repos needs a map
above them: which repo owns what, and which contracts cross repo lines. No
single bundle can show that, and a planning agent can't read every bundle to
find out.

A meta repo is a separate git repo that holds that map. For each child repo
it keeps a summary of the child's bundle, never the bundle itself: the units
(services, modules, components), the edges between them that the child bundle
declares, and the identifiers each unit provides and uses. From those
summaries it derives one page per domain per repo and one page per
cross-repo contract. An agent searches it to find the few repos a feature
touches, then works in each repo with that repo's own bundle.

```bash
catalogify meta init my-meta && cd my-meta && git init
# edit repos.yaml: the repos, how each splits into domains, the contracts
catalogify meta sync dc=../dc/knowledge edge=../edge/docs/kb
catalogify meta derive
catalogify validate . --config .okf-config.yml
git add -A && git commit -m "meta: first derive" && catalogify verify .
```

Links on the derived pages go to each child page on its forge, at the commit
that was summarised. A cross-repo edge is a name match: the consumer's page
names an identifier the provider lists. That is evidence of a caller, not
proof, and every contract page says so. Contracts that aren't shared names,
such as queues, shared schemas and deployment repos, are written by hand
with the agent's help. Rebuilds keep each page's `# Notes` and
`open_questions`, and never touch a page without the `generated_by` marker.

`sync` reads local paths only. In CI, clone each child's bundle directory
with a sparse, shallow clone, then sync and derive:

```bash
git clone --depth 1 --filter=blob:none --sparse "$REMOTE" "workspace/$NAME"
git -C "workspace/$NAME" sparse-checkout set "$BUNDLE_PATH"
catalogify meta sync "$NAME=workspace/$NAME/$BUNDLE_PATH" && catalogify meta derive
```
