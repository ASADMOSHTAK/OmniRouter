"""Turn a vendored awesome-llm-apps project into OmniRouter evidence inputs.

Every vendored app becomes a *workload template*: an ``app_tag`` (its vendored path, which
the fingerprinter already uses to split workloads), a suggested step kind, and one synthetic
``NormalizedRequest`` describing "run this app" — the seed a replay (ROADMAP PR 7) would
execute against a candidate pool. These are templates, not production traffic: they carry no
response and no usage, and must never be quoted as measured evidence. Ingesting them creates
the workload; real requests from running the app replace them.
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any

from omni.apps.registry import AwesomeApp
from omni.ingest.schema import Message, NormalizedRequest, Params


def app_tag_for(app: AwesomeApp) -> str:
    """Vendored path capped to the schema's 120 chars, hash-suffixed when truncated."""
    if len(app.path) <= 120:
        return app.path
    digest = hashlib.sha256(app.path.encode()).hexdigest()[:8]
    return f"{app.path[:111]}-{digest}"


def workload_hint(app: AwesomeApp) -> dict[str, Any]:
    """Fingerprint-adjacent seed facts for one app (stored on a future Workload row)."""
    return {
        "app_tag": app_tag_for(app),
        "source_path": app.path,
        "step_kind": app.suggested_step_kind,
        "capabilities": list(app.capabilities),
        "providers_seen": list(app.providers),
        "entrypoints": list(app.entrypoints),
        "manifests": list(app.manifests),
        "upstream_url": app.upstream_url,
    }


def app_to_request(app: AwesomeApp, ts: datetime | None = None) -> NormalizedRequest:
    """One synthetic NormalizedRequest template for ``app`` (validated on construction)."""
    system = (
        f"You are running the vendored awesome-llm-apps project {app.title!r} "
        f"({app.path}). {app.description} "
        f"Entrypoints: {', '.join(app.entrypoints) or 'see README'}. "
        f"Workload hints: step_kind={app.suggested_step_kind}, "
        f"capabilities={', '.join(app.capabilities) or 'general'}."
    ).strip()
    return NormalizedRequest(
        request_id=f"awesome-{app.app_id}"[:80],
        ts=ts or datetime.now(UTC),
        source="import",
        app_tag=app_tag_for(app),
        params=Params(),
        messages=[
            Message(role="system", content=system),
            Message(
                role="user",
                content=f"Run or adapt {app.title}: {app.description or app.path}",
            ),
        ],
    )


def apps_to_jsonl(apps: list[AwesomeApp]) -> str:
    """JSONL lines that ``omni ingest --from`` accepts, one per app."""
    return "".join(app_to_request(a).model_dump_json() + "\n" for a in apps)
