# ADR 0008: Vendor awesome-llm-apps as a source tree; port its panel/scoring patterns into v2

Date: 2026-12-25. Status: accepted.

## Context

`Shubhamsaboo/awesome-llm-apps` (Apache-2.0, the same license as OmniRouter) is a collection
of ~150 runnable LLM apps (starter/advanced agents, RAG tutorials, voice and MCP agents,
crash courses, coding-agent skills). On their own they are demos; for OmniRouter they are
valuable twice over: as ready-made *workloads* to replay model swaps against, and as a mined
source of patterns the ROADMAP already calls for (PR 9 deterministic checkers, PR 10 pairwise
panel judging) — notably the LLM Panel Agent Team's blind, shuffled, position-aware panel,
Mixture-of-Agents' failure-isolated candidate runs, the Financial Claim Verifier's
input-checking, and the Notary skill's "no receipt, no number" rule.

Copying the whole repository naively would add ~52 MB / 1,800 files (a 20 MB demo video,
gallery images, JS lockfiles) that no review could ever audit, and would fight this repo's
own tooling (ruff, the 1 MiB pre-commit limit, gitleaks over full history).

## Decision

- **Vendor a pinned source snapshot** at `third_party/awesome-llm-apps/` (commit
  `4e7cb56c5d241f000c744a4cbb7246666c8b5f09`): all code and documentation files, omitting
  binary media (mp4/gif/png/jpg/svg/ico), package lockfiles, and files over 900 KB
  (`omni.apps.registry.vendorable`). Result: 1,622 files so the tree stays runnable and
  reviewable; omitted binaries remain at the pinned upstream commit. Refresh procedure:
  `scripts/vendor_awesome_llm_apps.py`. `third_party/` is excluded from ruff and from the
  whitespace/yaml pre-commit hooks like the v1 tree; gitleaks still scans it, with a narrow
  allowlist only for upstream `.env.example` placeholders.
- **Generate, don't hand-maintain, the catalog.** `omni.apps.registry.scan_tree` discovers
  apps in the vendored tree (README/SKILL + code/manifest) and generates the shipped
  `src/omni/data/awesome_apps.yaml` (157 apps at vendor time). A test
  (`test_shipped_catalog_matches_vendored_tree`) fails on drift.
- **Apps become workload templates.** `omni.apps.export` turns each app into an
  `app_tag`-keyed `NormalizedRequest` seed (`omni apps export`) that `omni ingest` accepts.
  Templates carry no response/usage and are never evidence; they exist so PR 7 replay has
  concrete workloads to run. Provider/capability/step-kind hints are documented keyword
  heuristics, regenerated with the catalog.
- **Port patterns, don't import apps.** Upstream apps are never executed by `omni` and no
  upstream dependency is added to `pyproject.toml`. What lands in v2 is the *logic*:
  `omni.scoring.checkers` (PR 9: JSON-schema, tool-call validity/agreement, refusal, and
  Notary-style numeric grounding) and `omni.scoring.panel` (PR 10 core: blind round-one
  runs with failure isolation, seeded anonymisation, position-swap pairwise judging with
  inconsistency-as-tie). Judge/caller seams are injected callables until the PR 7 provider
  adapter exists.

## Consequences

- Refreshing upstream is one script run plus a diff of the regenerated catalog; the pinned
  commit in the catalog header is the provenance record (no git submodule: the snapshot must
  survive a plain clone, and submodule pointers hide 8 MB of code from reviewers).
- The vendored tree duplicates upstream demos we do not maintain; bug fixes land only via
  re-vendoring, and OmniRouter-owned fixes must go to `src/omni/{apps,scoring}`, never patched
  into `third_party/` (the drift test would still pass, but the next refresh would silently
  revert them — the integration doc says so explicitly).
- The shipped catalog is generated YAML inside the wheel (`src/omni/data/`), so
  `omni apps list` works from an installed package without the vendored tree; `omni apps show`
  prints the in-repo path for when the tree is present.
- Scoring PRs 9–10 are delivered as pure libraries plus `omni check`; the `Score`/`ReplayRun`
  DB entities and calibrated-judge learning remain PR 9–11 work against the real replay runner.
