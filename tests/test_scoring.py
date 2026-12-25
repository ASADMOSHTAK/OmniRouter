"""Deterministic checkers + blind panel judge (patterns ported from awesome-llm-apps)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from omni.cli import app
from omni.ingest.schema import Message, Response, ToolCall
from omni.scoring import (
    PanelAnswer,
    ScoreContext,
    anonymise,
    judge_pairwise,
    numeric_grounding,
    parse_positions,
    run_checkers,
    run_round_one,
    shuffled_letters,
    tool_agreement,
    tool_call_validity,
)

runner = CliRunner()

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    }
]


def _ctx(**kw) -> ScoreContext:
    base: dict = {
        "messages": [Message(role="user", content="Revenue was 480 in FY2025, costs 360.")],
        "tools": TOOLS,
        "candidate": Response(content="Revenue 480 after costs of 360."),
    }
    base.update(kw)
    return ScoreContext(**base)


def _by_name(results):
    return {r.checker: r for r in results}


# ---------------------------------------------------------------- numeric grounding (Notary)


def test_numeric_grounding_passes_backed_numbers():
    r = numeric_grounding(_ctx())
    assert r.passed and r.score == 1.0


def test_numeric_grounding_rejects_invented_number():
    # Financial Claim Verifier lesson: correct-looking arithmetic over invented inputs fails.
    ctx = _ctx(candidate=Response(content="Revenue 480 and 999."))
    r = numeric_grounding(ctx)
    assert not r.passed
    assert "999" in r.detail
    assert r.score == pytest.approx(0.5)


def test_numeric_grounding_large_numbers_are_single_tokens():
    ctx = _ctx(
        messages=[Message(role="user", content="Budget is 10000 exactly.")],
        candidate=Response(content="Budget 10000, reserve 9999."),
    )
    r = numeric_grounding(ctx)
    assert not r.passed and "9999" in r.detail and r.score == pytest.approx(0.5)
    backed = _ctx(
        messages=[Message(role="user", content="Budget is 10,000 exactly.")],
        candidate=Response(content="Budget 10000."),
    )
    assert numeric_grounding(backed).passed


def test_numeric_grounding_honest_rounding_and_incumbent_numbers():
    ctx = _ctx(
        candidate=Response(content="About 480.0 units."),
        incumbent=Response(content="exactly 480"),
    )
    assert numeric_grounding(ctx).passed


# ---------------------------------------------------------------- json schema


def test_json_schema_checker():
    schema = {
        "type": "object",
        "required": ["margin"],
        "properties": {"margin": {"type": "number"}, "unit": {"type": "string", "enum": ["%"]}},
    }
    ok = _ctx(candidate=Response(content='{"margin": 25, "unit": "%"}'), json_schema=schema)
    assert _by_name(run_checkers(ok))["json_schema"].passed

    bad = _ctx(candidate=Response(content='{"unit": "usd"}'), json_schema=schema)
    result = _by_name(run_checkers(bad))["json_schema"]
    assert not result.passed and "margin" in result.detail

    not_json = _ctx(candidate=Response(content="margin is 25"), json_schema=schema)
    assert not _by_name(run_checkers(not_json))["json_schema"].passed

    neutral = _by_name(run_checkers(_ctx()))["json_schema"]
    assert neutral.passed and "neutral" in neutral.detail


# ---------------------------------------------------------------- tool calls


def test_tool_call_validity_openai_shape():
    good = _ctx(
        candidate=Response(
            content="",
            tool_calls=[ToolCall(name="get_weather", arguments={"city": "Basrah"})],
        )
    )
    assert tool_call_validity(good).passed

    missing = _ctx(candidate=Response(tool_calls=[ToolCall(name="get_weather", arguments={})]))
    r = tool_call_validity(missing)
    assert not r.passed and "city" in r.detail

    unknown = _ctx(candidate=Response(tool_calls=[ToolCall(name="book_flight", arguments={})]))
    assert not tool_call_validity(unknown).passed

    as_string = _ctx(
        candidate=Response(
            tool_calls=[ToolCall(name="get_weather", arguments='{"city": "Basrah"}')]
        )
    )
    assert tool_call_validity(as_string).passed


def test_tool_agreement_allows_extra_arguments():
    incumbent = Response(tool_calls=[ToolCall(name="get_weather", arguments={"city": "Basrah"})])
    candidate = Response(
        tool_calls=[
            ToolCall(name="get_weather", arguments={"city": "Basrah", "units": "c"}),
            ToolCall(name="get_weather", arguments={"city": "Basrah"}),
        ]
    )
    r = tool_agreement(_ctx(candidate=candidate, incumbent=incumbent))
    assert not r.passed  # extra call: sequence lengths differ
    assert r.score == pytest.approx(0.5)

    exact = _ctx(
        candidate=Response(
            tool_calls=[ToolCall(name="get_weather", arguments={"city": "Basrah", "units": "c"})]
        ),
        incumbent=incumbent,
    )
    assert tool_agreement(exact).passed


def test_refusal_only_fails_when_incumbent_answered():
    results = _by_name(run_checkers(_ctx(candidate=Response(content="I'm sorry, I can't help."))))
    assert not results["refusal"].passed
    both = _by_name(
        run_checkers(
            _ctx(
                candidate=Response(content="I can't do that."),
                incumbent=Response(content="I cannot do that either."),
            )
        )
    )
    assert both["refusal"].passed


# ---------------------------------------------------------------- panel (LLM Panel port)


def test_parse_positions_tolerates_markdown():
    text = (
        "* **UPHOLD: A1** stands\n2. REJECT: Reviewer B3 is wrong\nCONCEDE C2\na line MISSED D4\n"
    )
    assert parse_positions(text) == [
        ("UPHOLD", "A1"),
        ("REJECT", "B3"),
        ("CONCEDE", "C2"),
    ]  # MISSED mid-line is not a position opener (upstream grammar)


def test_run_round_one_validates_roster_before_any_call():
    calls = []

    def caller(model, prompt):
        calls.append(model)
        return PanelAnswer(model=model, text="review")

    for bad in ([], ["a", "a"], ["a", ""], [" "]):
        with pytest.raises(ValueError):
            run_round_one(caller, bad, "review")
    assert calls == []


def test_run_round_one_isolates_failures_and_keeps_order():
    def caller(model, prompt):
        if model == "bad":
            raise RuntimeError("vendor down")
        return PanelAnswer(model=model, text=model.upper(), cost=0.01)

    answers = run_round_one(caller, ["m-b", "bad", "m-a"], "prompt")
    assert [a.model for a in answers] == ["m-b", "bad", "m-a"]
    assert answers[1].status == "error" and "vendor down" in answers[1].error
    assert sum(a.cost for a in answers) == pytest.approx(0.02)


def test_anonymise_is_a_seeded_permutation():
    answers = [PanelAnswer(model=f"m{i}") for i in range(5)]
    first = anonymise(answers, seed=7)
    assert sorted(first) == ["A", "B", "C", "D", "E"]
    assert {a.model for a in first.values()} == {f"m{i}" for i in range(5)}
    assert anonymise(answers, seed=7) == first  # same seed, same letters (reproducible)
    assert shuffled_letters(3, seed=1) == shuffled_letters(3, seed=1)


# ---------------------------------------------------------------- pairwise judge


def _judge_preferring(text: str):
    """Fake judge: picks whichever candidate text contains `text`."""

    def judge(prompt: str) -> str:
        x = prompt.split("Candidate X:\n", 1)[1].split("\n\n", 1)[0]
        return "WINNER: X" if text in x else "WINNER: Y"

    return judge


def test_pairwise_consistent_winner():
    result = judge_pairwise(
        _judge_preferring("the good answer"), "q?", "the good answer", "the bad answer"
    )
    assert result.winner == "A" and result.consistent


def test_pairwise_position_bias_is_a_flagged_tie():
    def always_first(prompt: str) -> str:
        return "WINNER: X"

    result = judge_pairwise(always_first, "q?", "answer one", "answer two")
    assert result.winner == "tie" and not result.consistent
    assert [v["order"] for v in result.verdicts] == ["AB", "BA"]


def test_pairwise_tie_verdicts():
    result = judge_pairwise(lambda p: "WINNER: TIE", "q?", "a", "b")
    assert result.winner == "tie" and result.consistent


# ---------------------------------------------------------------- CLI


def test_cli_check(tmp_path: Path):
    payload = {
        "messages": [{"role": "user", "content": "Revenue 480, costs 360."}],
        "tools": TOOLS,
        "response": {"content": "Revenue 480. Margin computes to 999."},
        "incumbent_response": {"content": "Revenue 480."},
        "json_schema": None,
    }
    file = tmp_path / "candidate.json"
    file.write_text(json.dumps(payload), encoding="utf-8")
    out = runner.invoke(app, ["check", "--file", str(file)])
    assert out.exit_code == 0
    assert "numeric_grounding" in out.stdout
    assert "FAIL" in out.stdout
