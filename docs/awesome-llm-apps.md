# awesome-llm-apps, merged into OmniRouter

Date: 2026-12-25. Decision record: [ADR 0008](adr/0008-vendor-awesome-llm-apps.md).

Upstream: <https://github.com/Shubhamsaboo/awesome-llm-apps> — *“AI agents, skills, and RAG
apps built with Gemini, OpenAI GPT, Claude and open-source models”*, Apache-2.0 (same license
as OmniRouter). Everything below is merged at pinned commit
`4e7cb56c5d241f000c744a4cbb7246666c8b5f09`.

## What was merged, in two layers

### 1. The collection itself — `third_party/awesome-llm-apps/`

A source snapshot of upstream: **1,622 files** (all Python/TypeScript apps, READMEs,
requirements, samples). Omitted: 138 binary/lock files (20 MB demo video, gallery
images/SVGs, `package-lock.json`/`pnpm-lock.yaml`/`uv.lock`, anything > 900 KB) — regenerable
or decorative, and still available at the pinned commit upstream. The upstream `LICENSE`
travels with the tree; attribution: © the awesome-llm-apps contributors (Shubhamsaboo et al.).

Nothing in `third_party/` is imported, linted, or executed by `omni` (`pyproject.toml` excludes
it from ruff, like the v1 tree). Treat it as a library shelf: read it, run an app from it
manually, or let the registry index it. **Never patch bugs there** — a refresh would revert
them. OmniRouter-owned code lives in `src/omni/apps/` and `src/omni/scoring/`.

### 2. The patterns our roadmap needed — ported into `src/omni/`

| Upstream project | OmniRouter port | Roadmap |
|---|---|---|
| `advanced_ai_agents/.../llm_panel_agent_team` (blind reviewers, shuffled letters, `UPHOLD/REJECT/CONCEDE/MISSED` positions, failure-isolated `ask`) | `omni.scoring.panel`: `run_round_one`, `anonymise`/`shuffled_letters`, `parse_positions`, roster validation before any paid call | PR 10 core |
| `starter_ai_agents/mixture_of_agents` (parallel candidates, keep successes, synthesize) | `run_round_one` failure contract; candidate-pool seam for PR 7 replay | PR 7/10 |
| `rag_tutorials/financial_claim_verifier` (never trust stated arithmetic; check every input cell) | `omni.scoring.checkers.numeric_grounding` (strict form: numbers must be *backed* by prompt/incumbent) | PR 9 |
| `agent_skills/notary` (“no receipt, no number”, honest rounding, `N/A` ≠ `0`) | same checker + its conservative-derived-number limitation, documented in the docstring | PR 9 |
| *(the collection as a whole)* | `omni.apps` registry + workload templates (below) | PR 5–7 inputs |

New CLI surface:

```bash
uv run omni apps list --show-categories     # 157 apps, categories from the vendored tree
uv run omni apps list --category rag
uv run omni apps show starter-ai-agents-mixture-of-agents
uv run omni apps export agent-skills-notary > /tmp/notary.jsonl   # NormalizedRequest template
uv run omni ingest --from /tmp/notary.jsonl                      # creates the workload

uv run omni check --file candidate.json     # deterministic checkers (PR 9), offline, no DB
# candidate.json: {"messages":[...], "tools":[...],
#   "response":{"content":..., "tool_calls":[...]},
#   "incumbent_response":{...}|null, "json_schema":{...}|null}
```

## The apps registry (`omni.apps`)

`scan_tree()` discovers an “app” as a directory with a README (any case) or `SKILL.md` **and**
direct code or a manifest; grouping indexes (crash-course module lists) drop out. For each app
it records entrypoints, manifests, dependency names (from `requirements.txt` / `pyproject.toml`
/ `package.json`), and keyword-heuristic providers and capabilities (`rag`, `tools`, `vision`,
`voice`, `multi_agent`, `structured_output`) plus a suggested fingerprint step kind. The result
is generated into `src/omni/data/awesome_apps.yaml` (shipped in the wheel, so `omni apps list`
works without the vendored tree) and guarded by a drift test against `third_party/`.

`omni.apps.export` maps an app to `workload_hint()` (app_tag = vendored path, step kind,
capabilities, entrypoints) and to one synthetic `NormalizedRequest` template. Templates have
**no response and no usage**: ingest them to materialize the workload, then replace them with
real traffic from running the app. Quoting a template as measured evidence would be exactly
the failure mode OmniRouter exists to prevent.

Categories at vendor time: `crash-course` 53, `advanced-agent` 35, `generative-ui` 14, `rag` 11,
`starter` 11, `agent-skill` 10, `plugin` 7, `advanced-app` 6, `mcp` 4, `voice` 4, `always-on` 2.

## Scoring (`omni.scoring`) — PR 9/10 state

Done now: five deterministic checkers (JSON-schema subset, tool-call validity for
OpenAI/Anthropic/plain tool shapes, incumbent tool agreement with extra-args tolerance,
refusal, numeric grounding) behind one `ScoreContext`, plus `omni check`; and the panel core
(round-one runs, seeded blind anonymisation, position-swapped pairwise judging where an
inconsistent judge is a flagged tie, not a silent average). Judges/callers are injected
callables — recorded fakes in tests, a PR 7 provider adapter in production.

Not done yet (unchanged roadmap items): `Score`/`ReplayRun` DB entities, judge calibration
against human labels, rubric generation per workload, and wiring the panel to real replays.

## Refreshing the snapshot

```bash
uv run python scripts/vendor_awesome_llm_apps.py --source /path/to/awesome-llm-apps
# or, without a local clone:  uv run python scripts/vendor_awesome_llm_apps.py   (clones HEAD)
uv run pytest   # the drift test proves catalog == tree before you commit
```

The script re-copies the source tree with the same exclusion rule
(`omni.apps.registry.vendorable`), re-scans, and stamps the catalog with the new upstream
commit. Review the catalog diff and the `third_party/` diff like any other change; if a ported
pattern's upstream original changed, update `src/omni/scoring/` in the same PR.

For the 157 projects grouped by what they *do* (their primary job, not their upstream
folder), see [agents-by-function.md](agents-by-function.md).
