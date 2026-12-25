"""Blind panel judging with position swap (ROADMAP PR 10, ported patterns).

Merges two upstream awesome-llm-apps patterns into OmniRouter's scoring stage:

* *LLM Panel Agent Team* (advanced_ai_agents/.../llm_panel_agent_team): every model answers
  independently, anonymised as letters in a per-judge shuffled order; a failed model is a
  row in the report, never an exception that kills the panel; the UPHOLD/REJECT/CONCEDE/
  MISSED position grammar is parsed tolerantly (markdown bullets/bold included).
* *Mixture of Agents* (starter_ai_agents/mixture_of_agents): run candidates in parallel,
  keep the successes, report the failures — one bad vendor call must not void the rest.

Adapted to a *pairwise judge*: the judge sees answers ``A`` and ``B`` anonymised as ``X``
and ``Y``, then sees them again **position-swapped**. Consistent winners are a real signal;
a judge whose winner flips with position is reporting position bias, so the pair is scored
a tie and flagged ``consistent=False`` instead of being silently averaged away (the exact
failure PR 10's review focus calls out). Judges are injected callables, so tests run offline
with recorded fakes and production wires any provider adapter (PR 7) behind the same seam.
"""

from __future__ import annotations

import random
import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Literal

# Ported verbatim in spirit from llm_panel_agent_team.py: a position line OPENS with a
# label (markdown tolerated); every finding reference on the rest of the line belongs to it.
POSITION = re.compile(r"^[\s>*\-\d.)]*\**\s*(UPHOLD|REJECT|CONCEDE|MISSED)\b\**\s*:?(.*)$", re.M)
REFERENCE = re.compile(r"\b([A-Z]\d+)\b")
_WINNER = re.compile(r"WINNER[:\s]+([XY])\b", re.I)


def parse_positions(text: str) -> list[tuple[str, str]]:
    """(label, reference) for every finding each position line argues about."""
    out: list[tuple[str, str]] = []
    for label, rest in POSITION.findall(text):
        out += [(label, ref) for ref in REFERENCE.findall(rest)]
    return out


@dataclass
class PanelAnswer:
    model: str
    text: str = ""
    status: str = "ok"  # ok | error
    seconds: float = 0.0
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    error: str = ""


# A caller asks one model one prompt. It may raise; run_round_one owns the failure contract.
PanelCaller = Callable[[str, str], PanelAnswer]
# A judge receives a judge prompt and returns free text naming a winner.
JudgeFn = Callable[[str], str]


def validate_roster(models: list[str]) -> None:
    """Reject empty/duplicate/blank rosters before any paid call (upstream contract)."""
    if not models:
        raise ValueError("panel roster is empty")
    if len(set(models)) != len(models):
        raise ValueError(f"panel roster has duplicates: {models}")
    if any(not m or not m.strip() for m in models):
        raise ValueError("panel roster contains a blank model id")


def run_round_one(caller: PanelCaller, models: list[str], prompt: str) -> list[PanelAnswer]:
    """Ask every model the identical prompt, independently, in roster order.

    A caller exception becomes ``status="error"`` on that model's row — one judge's outage
    must not take the panel down after the others have been paid for (upstream ``ask``).
    """
    validate_roster(models)
    answers: list[PanelAnswer] = []
    for model in models:
        started = time.time()
        try:
            answer = caller(model, prompt)
            answer.seconds = answer.seconds or (time.time() - started)
            answers.append(answer)
        except Exception as e:  # noqa: BLE001 - isolation is the contract, see docstring
            answers.append(
                PanelAnswer(
                    model=model, status="error", seconds=time.time() - started, error=str(e)
                )
            )
    return answers


def shuffled_letters(count: int, seed: int) -> list[str]:
    """Letters A.. for ``count`` answers in a seeded shuffle (per-judge anonymisation)."""
    indices = list(range(count))
    random.Random(seed).shuffle(indices)
    return [chr(ord("A") + i) for i in indices]


def anonymise(answers: list[PanelAnswer], seed: int) -> dict[str, PanelAnswer]:
    """Map shuffled letters to answers: ``{"A": <some model>, ...}`` for one judge's view."""
    letters = shuffled_letters(len(answers), seed)
    return {letter: answers[idx] for letter, idx in zip(letters, range(len(answers)), strict=True)}


def build_pairwise_prompt(prompt: str, x_text: str, y_text: str, rubric: str = "") -> str:
    parts = [
        "You are judging two candidate answers to the same task. The candidates are "
        "anonymised as X and Y; judge the text only.",
        f"Task:\n{prompt}",
        f"Candidate X:\n{x_text}",
        f"Candidate Y:\n{y_text}",
    ]
    if rubric:
        parts.append(f"Rubric:\n{rubric}")
    parts.append(
        "Reply with exactly one line: WINNER: X, WINNER: Y, or WINNER: TIE. "
        "Judge correctness and completeness against the task; ignore ordering."
    )
    return "\n\n".join(parts)


def parse_verdict(text: str) -> Literal["X", "Y", "tie"] | None:
    match = _WINNER.search(text)
    if match:
        return match.group(1).upper()  # type: ignore[return-value]
    lowered = text.lower()
    if "tie" in lowered:
        return "tie"
    return None


@dataclass(frozen=True)
class PairwiseResult:
    winner: Literal["A", "B", "tie"]
    consistent: bool
    verdicts: list[dict[str, str]] = field(default_factory=list)  # [{order, raw, parsed}]


def _winner_of(parsed: str | None, order: str) -> Literal["A", "B", "tie"] | None:
    if parsed is None:
        return None
    if parsed == "tie":
        return "tie"
    if order == "AB":  # X == A, Y == B
        return "A" if parsed == "X" else "B"
    return "B" if parsed == "X" else "A"  # BA: X == B, Y == A


def judge_pairwise(
    judge: JudgeFn,
    prompt: str,
    answer_a: str,
    answer_b: str,
    rubric: str = "",
) -> PairwiseResult:
    """Position-swapped pairwise verdict: same judge, both orders, anonymised X/Y.

    Consistent non-tie verdicts win; any disagreement (including a tie in one order and a
    winner in the other, or an unparsable verdict) is reported ``consistent=False`` and
    scored as a tie — evidence of position bias, not of equal quality.
    """
    verdicts: list[dict[str, str]] = []
    winners: list[Literal["A", "B", "tie"] | None] = []
    for order, x_text, y_text in (("AB", answer_a, answer_b), ("BA", answer_b, answer_a)):
        raw = judge(build_pairwise_prompt(prompt, x_text, y_text, rubric))
        parsed = parse_verdict(raw)
        verdicts.append({"order": order, "raw": raw.strip()[:200], "parsed": parsed or ""})
        winners.append(_winner_of(parsed, order))
    first, second = winners
    if first is not None and first == second:
        return PairwiseResult(winner=first, consistent=True, verdicts=verdicts)
    return PairwiseResult(winner="tie", consistent=False, verdicts=verdicts)
