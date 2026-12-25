"""Deterministic scorers for one candidate response (ROADMAP PR 9).

Ported patterns, credited in docs/awesome-llm-apps.md:

* *Financial Claim Verifier* (rag_tutorials): a claim is only as good as its inputs —
  check every input instead of trusting the model's arithmetic. Adapted here as
  ``numeric_grounding``: every number in the candidate must appear in the prompt/incumbent.
* *Notary* (agent_skills): "no receipt, no number" — an unbacked figure fails even when the
  prose reads well, and honest rounding of a backed figure passes (``480`` ~ ``480.0``).
* The PR 9 checker list itself: JSON-schema validity, tool-call validity against the offered
  schemas, and agreement with the incumbent's tool calls.

Everything here is pure and offline: no provider calls, no database. A checker that does not
apply (no schema, no incumbent, no tool calls) passes neutrally with score 1.0 and says why,
so ``overall`` never punishes a response for a check nobody asked for.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict, Field

from omni.ingest.schema import Message, Response

_NUMBER = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
_REFUSAL_MARKERS = (
    "i can't",
    "i cannot",
    "i can not",
    "i'm sorry",
    "i am sorry",
    "as an ai",
    "i'm unable",
    "i am unable",
    "unable to comply",
    "not able to help",
)


@dataclass(frozen=True)
class ScoreContext:
    messages: list[Message] = field(default_factory=list)
    tools: list[dict[str, Any]] = field(default_factory=list)
    candidate: Response = field(default_factory=Response)
    incumbent: Response | None = None
    json_schema: dict[str, Any] | None = None


@dataclass(frozen=True)
class ScoreResult:
    checker: str
    passed: bool
    score: float  # 0..1
    detail: str = ""


class Scorer(Protocol):
    name: str

    def score(self, ctx: ScoreContext) -> ScoreResult: ...


class CheckInput(BaseModel):
    """Shape accepted by ``omni check --file`` (one candidate vs its context)."""

    model_config = ConfigDict(extra="forbid")

    messages: list[Message] = Field(default_factory=list)
    tools: list[dict[str, Any]] = Field(default_factory=list)
    response: Response = Field(default_factory=Response)
    incumbent_response: Response | None = None
    json_schema: dict[str, Any] | None = None

    def context(self) -> ScoreContext:
        return ScoreContext(
            messages=self.messages,
            tools=self.tools,
            candidate=self.response,
            incumbent=self.incumbent_response,
            json_schema=self.json_schema,
        )


def _numbers(text: str) -> list[float]:
    out: list[float] = []
    for token in _NUMBER.findall(text):
        try:
            out.append(float(token.replace(",", "")))
        except ValueError:  # pragma: no cover - regex only matches numerics
            continue
    return out


def _message_text(message: Message) -> str:
    if isinstance(message.content, str):
        return message.content
    if isinstance(message.content, list):
        parts = []
        for part in message.content:
            if isinstance(part, dict):
                parts.append(str(part.get("text", "")))
        return " ".join(parts)
    return ""


def _tool_name(tool: dict[str, Any]) -> str | None:
    """Name of an offered tool in OpenAI, Anthropic or plain shapes."""
    if isinstance(tool.get("name"), str):
        return tool["name"]
    fn = tool.get("function")
    if isinstance(fn, dict) and isinstance(fn.get("name"), str):
        return fn["name"]
    return None


def _tool_parameters(tool: dict[str, Any]) -> dict[str, Any]:
    if isinstance(tool.get("input_schema"), dict):
        return tool["input_schema"]
    if isinstance(tool.get("parameters"), dict):
        return tool["parameters"]
    fn = tool.get("function")
    if isinstance(fn, dict) and isinstance(fn.get("parameters"), dict):
        return fn["parameters"]
    return {}


def _arguments(call: Any) -> tuple[dict[str, Any] | None, str]:
    """(args dict, error) for one ToolCall; providers send args as dict or JSON string."""
    args = getattr(call, "arguments", None)
    if args is None:
        return {}, ""
    if isinstance(args, dict):
        return args, ""
    if isinstance(args, str):
        try:
            parsed = json.loads(args)
        except json.JSONDecodeError as e:
            return None, f"arguments are not valid JSON: {e}"
        return (parsed if isinstance(parsed, dict) else None), (
            "" if isinstance(parsed, dict) else "arguments JSON is not an object"
        )
    return None, f"arguments have unsupported type {type(args).__name__}"


def _validate_schema(value: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """The JSON-Schema subset checkers need: type, required, properties, items, enum."""
    errors: list[str] = []
    expected = schema.get("type")
    if expected == "object" and not isinstance(value, dict):
        return [f"{path}: expected object, got {type(value).__name__}"]
    if expected == "array" and not isinstance(value, list):
        return [f"{path}: expected array, got {type(value).__name__}"]
    if expected == "string" and not isinstance(value, str):
        return [f"{path}: expected string, got {type(value).__name__}"]
    if expected in ("integer", "number") and (
        not isinstance(value, (int, float)) or isinstance(value, bool)
    ):
        return [f"{path}: expected {expected}, got {type(value).__name__}"]
    if expected == "boolean" and not isinstance(value, bool):
        return [f"{path}: expected boolean, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in enum {schema['enum']!r}")
    if isinstance(value, dict):
        for key in schema.get("required", []) or []:
            if key not in value:
                errors.append(f"{path}: missing required {key!r}")
        for key, sub in (schema.get("properties") or {}).items():
            if key in value:
                errors.extend(_validate_schema(value[key], sub, f"{path}.{key}"))
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(value):
            errors.extend(_validate_schema(item, schema["items"], f"{path}[{i}]"))
    return errors


# --------------------------------------------------------------------------- checkers


def json_schema_checker(ctx: ScoreContext) -> ScoreResult:
    if not ctx.json_schema:
        return ScoreResult("json_schema", True, 1.0, "no schema supplied (neutral)")
    content = ctx.candidate.content or ""
    try:
        parsed = json.loads(content)
    except (json.JSONDecodeError, ValueError) as e:
        return ScoreResult("json_schema", False, 0.0, f"content is not JSON: {e}")
    errors = _validate_schema(parsed, ctx.json_schema)
    if errors:
        return ScoreResult("json_schema", False, 0.0, "; ".join(errors[:5]))
    return ScoreResult("json_schema", True, 1.0, "valid against schema")


def tool_call_validity(ctx: ScoreContext) -> ScoreResult:
    calls = ctx.candidate.tool_calls
    if not calls:
        return ScoreResult("tool_call_validity", True, 1.0, "no tool calls (neutral)")
    offered = {_tool_name(t): t for t in ctx.tools}
    problems: list[str] = []
    for call in calls:
        tool = offered.get(call.name)
        if tool is None:
            problems.append(f"{call.name!r} is not an offered tool")
            continue
        args, err = _arguments(call)
        if err:
            problems.append(f"{call.name}: {err}")
            continue
        required = _tool_parameters(tool).get("required", []) or []
        missing = [k for k in required if k not in (args or {})]
        if missing:
            problems.append(f"{call.name}: missing required arguments {missing}")
    if problems:
        valid = len(calls) - len(problems)
        return ScoreResult("tool_call_validity", False, valid / len(calls), "; ".join(problems[:5]))
    return ScoreResult("tool_call_validity", True, 1.0, f"{len(calls)} call(s) valid")


def tool_agreement(ctx: ScoreContext) -> ScoreResult:
    incumbent_calls = (ctx.incumbent.tool_calls if ctx.incumbent else []) or []
    if not incumbent_calls:
        return ScoreResult("tool_agreement", True, 1.0, "incumbent made no tool calls (neutral)")
    candidate_calls = ctx.candidate.tool_calls
    matched = 0
    for inc, cand in zip(incumbent_calls, candidate_calls, strict=False):
        if inc.name != cand.name:
            continue
        inc_args, _ = _arguments(inc)
        cand_args, _ = _arguments(cand)
        if inc_args is None or cand_args is None:
            continue
        # Compatible = same values for every argument the incumbent supplied; extra
        # candidate arguments are allowed (a cheaper model may legitimately add detail).
        if all(cand_args.get(k) == v for k, v in inc_args.items()):
            matched += 1
    total = max(len(incumbent_calls), len(candidate_calls))
    score = matched / total if total else 1.0
    detail = f"{matched}/{total} incumbent call(s) matched by name and compatible arguments"
    return ScoreResult(
        "tool_agreement", matched == len(incumbent_calls) and score == 1.0, score, detail
    )


def _is_refusal(text: str | None) -> bool:
    lowered = (text or "").lower()
    return any(marker in lowered for marker in _REFUSAL_MARKERS)


def refusal_checker(ctx: ScoreContext) -> ScoreResult:
    if not _is_refusal(ctx.candidate.content):
        return ScoreResult("refusal", True, 1.0, "no refusal markers")
    if ctx.incumbent is not None and _is_refusal(ctx.incumbent.content):
        return ScoreResult("refusal", True, 1.0, "incumbent also refused (agreement)")
    return ScoreResult("refusal", False, 0.0, "candidate refused where incumbents did not")


def numeric_grounding(ctx: ScoreContext) -> ScoreResult:
    """Every candidate number must be backed by the prompt or the incumbent (Notary rule).

    Conservative by design: a *derived* number (a margin computed from backed inputs) is
    unbacked here unless a source states it — the checker errs towards failing, so derived
    figures should be quoted back from tool results or the incumbent response. (Notary's
    ``calc`` receipts are the richer version of this rule; porting them is PR 10+ work.)
    """
    candidate_numbers = _numbers(ctx.candidate.content or "")
    if not candidate_numbers:
        return ScoreResult("numeric_grounding", True, 1.0, "no numbers in candidate (neutral)")
    allowed: set[float] = set()
    for message in ctx.messages:
        allowed.update(_numbers(_message_text(message)))
    if ctx.incumbent is not None:
        allowed.update(_numbers(ctx.incumbent.content or ""))
    unbacked = [n for n in candidate_numbers if n not in allowed]
    if unbacked:
        shown = ", ".join(str(int(n) if float(n).is_integer() else n) for n in unbacked[:5])
        grounded = len(candidate_numbers) - len(unbacked)
        return ScoreResult(
            "numeric_grounding",
            False,
            grounded / len(candidate_numbers),
            f"unbacked number(s): {shown}",
        )
    return ScoreResult(
        "numeric_grounding", True, 1.0, f"{len(candidate_numbers)} number(s) all grounded"
    )


# --------------------------------------------------------------------------- runner


class _FnScorer:
    def __init__(self, name: str, fn: Any) -> None:
        self.name = name
        self._fn = fn

    def score(self, ctx: ScoreContext) -> ScoreResult:
        return self._fn(ctx)


def default_checkers() -> list[Scorer]:
    return [
        _FnScorer("json_schema", json_schema_checker),
        _FnScorer("tool_call_validity", tool_call_validity),
        _FnScorer("tool_agreement", tool_agreement),
        _FnScorer("refusal", refusal_checker),
        _FnScorer("numeric_grounding", numeric_grounding),
    ]


def run_checkers(ctx: ScoreContext, scorers: list[Scorer] | None = None) -> list[ScoreResult]:
    return [s.score(ctx) for s in (scorers or default_checkers())]


def overall(results: list[ScoreResult]) -> tuple[bool, float]:
    """(all passed, mean score). Equal weights: PR 11 may learn real weights later."""
    if not results:
        return True, 1.0
    return all(r.passed for r in results), sum(r.score for r in results) / len(results)
