"""Vendored awesome-llm-apps registry: discovery, shipped catalog, CLI, export."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from omni.apps import (
    DEFAULT_VENDORED_ROOT,
    AppsError,
    app_to_request,
    apps_to_jsonl,
    find_apps,
    get_app,
    load_catalog,
    scan_tree,
    workload_hint,
)
from omni.cli import app
from omni.ingest.schema import NormalizedRequest

runner = CliRunner()


def _tree(tmp_path: Path) -> Path:
    # a starter app with the usual shape
    starter = tmp_path / "starter_ai_agents" / "demo_agent"
    starter.mkdir(parents=True)
    (starter / "README.md").write_text(
        "# Demo Agent\n\nUses OpenAI function calling tools to plan trips.\n", encoding="utf-8"
    )
    (starter / "app.py").write_text("print('hi')\n", encoding="utf-8")
    (starter / "requirements.txt").write_text("openai>=1.0\nstreamlit\n", encoding="utf-8")
    # a coding-agent skill: SKILL.md + scripts/, no manifest
    skill = tmp_path / "agent_skills" / "demo-skill"
    (skill / "scripts").mkdir(parents=True)
    (skill / "SKILL.md").write_text("# demo-skill\n\nChecks numbers.\n", encoding="utf-8")
    (skill / "scripts" / "check.py").write_text("print('ok')\n", encoding="utf-8")
    # a grouping directory: README only, no code/manifest -> not an app
    group = tmp_path / "ai_agent_framework_crash_course" / "course"
    (group / "1_mod").mkdir(parents=True)
    (group / "README.md").write_text("# Course index\n", encoding="utf-8")
    (group / "1_mod" / "README.MD").write_text("# Mod\n\nA module.\n", encoding="utf-8")
    (group / "1_mod" / "main.py").write_text("print(1)\n", encoding="utf-8")
    return tmp_path


def test_scan_discovers_apps_and_skips_index_dirs(tmp_path):
    apps = scan_tree(_tree(tmp_path))
    by_path = {a.path: a for a in apps}
    assert set(by_path) == {
        "starter_ai_agents/demo_agent",
        "agent_skills/demo-skill",
        "ai_agent_framework_crash_course/course/1_mod",
    }
    demo = by_path["starter_ai_agents/demo_agent"]
    assert demo.category == "starter"
    assert demo.title == "Demo Agent"
    assert demo.dependencies == ["openai", "streamlit"]
    assert demo.providers == ["openai"]
    assert "tools" in demo.capabilities
    assert demo.suggested_step_kind == "first_turn"
    skill = by_path["agent_skills/demo-skill"]
    assert skill.category == "agent-skill"
    assert skill.entrypoints == ["scripts/check.py"]


def test_find_and_get(tmp_path):
    apps = scan_tree(_tree(tmp_path))
    assert [a.app_id for a in find_apps(apps, category="starter")] == [
        "starter-ai-agents-demo-agent"
    ]
    assert [a.app_id for a in find_apps(apps, search="openai")] == ["starter-ai-agents-demo-agent"]
    assert get_app(apps, "agent_skills/demo-skill").category == "agent-skill"
    with pytest.raises(AppsError, match="unknown app"):
        get_app(apps, "nope")


def test_export_round_trips_through_ingest_schema(tmp_path):
    apps = scan_tree(_tree(tmp_path))
    demo = get_app(apps, "starter-ai-agents-demo-agent")
    req = app_to_request(demo)
    assert isinstance(req, NormalizedRequest)
    assert req.app_tag == demo.path
    assert req.response is None and req.usage.input == 0
    line = apps_to_jsonl([demo]).strip()
    assert NormalizedRequest.model_validate_json(line).request_id == req.request_id
    hint = workload_hint(demo)
    assert hint["app_tag"] == demo.path and hint["step_kind"] == "first_turn"


# ---------------------------------------------------------------- shipped catalog


def test_shipped_catalog_is_populated_and_unique():
    catalog = load_catalog()
    assert len(catalog.apps) >= 100
    assert catalog.source["license"] == "Apache-2.0"
    assert catalog.source["commit"]
    ids = [a.app_id for a in catalog.apps]
    assert len(ids) == len(set(ids))
    # the upstream projects this integration actually ports from must be present
    paths = {a.path for a in catalog.apps}
    assert "advanced_ai_agents/multi_agent_apps/agent_teams/llm_panel_agent_team" in paths
    assert "starter_ai_agents/mixture_of_agents" in paths
    assert "agent_skills/notary" in paths
    assert "rag_tutorials/financial_claim_verifier" in paths


def test_shipped_catalog_matches_vendored_tree():
    """Drift guard: regenerate the scan and compare ids (run the vendor script to fix)."""
    if not DEFAULT_VENDORED_ROOT.is_dir():
        pytest.skip("vendored tree not present")
    scanned = {a.app_id for a in scan_tree(DEFAULT_VENDORED_ROOT)}
    shipped = {a.app_id for a in load_catalog().apps}
    assert scanned == shipped, "catalog drift: run scripts/vendor_awesome_llm_apps.py"


# ---------------------------------------------------------------- CLI


def test_cli_apps_list_show_export():
    listed = runner.invoke(app, ["apps", "list", "--show-categories"])
    assert listed.exit_code == 0
    assert "starter" in listed.stdout

    shown = runner.invoke(
        app,
        ["apps", "show", "starter_ai_agents/mixture_of_agents"],
    )
    assert shown.exit_code == 0
    assert "Mixture of Agents" in shown.stdout
    assert "third_party/awesome-llm-apps/starter_ai_agents/mixture_of_agents" in shown.stdout

    exported = runner.invoke(app, ["apps", "export", "agent-skills-notary"])
    assert exported.exit_code == 0
    req = NormalizedRequest.model_validate_json(exported.stdout.strip())
    assert req.app_tag == "agent_skills/notary"

    missing = runner.invoke(app, ["apps", "show", "no-such-app"])
    assert missing.exit_code != 0
