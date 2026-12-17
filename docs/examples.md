# Recorded examples

## Worked examples

Browse the [Apache Airflow catalog](https://github.com/agentic-ai-demos/airflow/tree/main/knowledge)
and the [Online Boutique catalog](https://github.com/agentic-ai-demos/microservices-demo/tree/main/knowledge).
The figures below describe recorded runs; the linked catalogs may change later.

| Recorded run | Apache Airflow | Online Boutique |
| --- | ---: | ---: |
| catalogify version | 0.8.0 | 0.7.0 |
| Concepts | 17 | 21 |
| Concept text, approximate tokens | **9,700** | **13,300** |
| Fresh input to generate | 101,559 tokens | 117,850 tokens |
| Total generation tokens, including cached input and output | 1,207,172 | 1,600,683 |
| Wall clock | 6 min 29 s | 8 min 19 s |
| Final verify findings | 0 | 0 |

Airflow's measured source tree was roughly **1.8 million lines**. Its catalog
was smaller than Boutique's because the run selected a coarser overview.
These runs show that a large source tree can produce a small context artifact;
they do not establish complete coverage or a fixed cost for every repository.
Concept token estimates use bytes divided by four. Generation usage includes
repeated input, with over 91% of input served from cache in both runs.

The initial Boutique run produced **17 verification findings**. A later run
with the verify-and-fix workflow ended with zero. That measures removal of
specific detectable errors, not proof that all prose is correct.
[EXPERIMENTS.md](../EXPERIMENTS.md) preserves the runs, costs, findings and caveats.
## What it runs on

Use it on a single repository, a monorepo, or a selected subtree. Concepts are
scoped by folder, with one Service concept per deployable unit at the chosen
scope. On large monorepos, tune the inventory cap, exclusions and concept
granularity rather than assuming the whole catalog will fit in one prompt.

The recorded Kubernetes inventory scanned 25,917 files and 500,022 lines of Go
in 2.1 seconds, producing 56 KB of JSON. That is collection time, not the time
needed for the agent to generate or review a catalog.

Git is optional for initial generation and structural validation. History
mining, repository verification and incremental updates require it.

| Capability | With git | Without git |
| --- | --- | --- |
| Inventory, concepts, indexes, structural validation | yes | yes |
| Churn ranking and lessons from commit history | yes | unavailable |
| Verification against git and tracked source | yes | skipped |
| Incremental update from log.md | yes | unavailable |

Outside git, the log records ``Commit: `none` `` and timestamps come from file
modification times. There is no commit baseline to diff against, so the agent
must explain that limitation and preserve human curation when planning a refresh.
Use a full-history checkout for history mining; shallow clones limit what can
be recovered, and the history command warns about them.
## Reproducing the benchmark

The Kubernetes measurements used commit `d5ccf7968e5`. To inspect the same
source revision and run the collection tools:

```bash
git clone --filter=blob:none --no-tags \
  https://github.com/kubernetes/kubernetes.git k8s
cd k8s
git checkout d5ccf7968e5
catalogify inventory
catalogify history pkg/kubelet/cm --limit 3
```

Then ask your agent to generate a catalog scoped to `pkg/kubelet`, validate it
and verify its references. The original coarse run produced nine concepts,
about 5,600 tokens in total, with a 676-token service entry. Those are observed
sizes, not a fixed token budget per service. Models, scope and chosen detail
will change the output. The original results remain in [EXPERIMENTS.md](../EXPERIMENTS.md).
