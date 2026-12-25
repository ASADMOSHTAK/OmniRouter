"""Registry of the vendored awesome-llm-apps projects (see docs/awesome-llm-apps.md).

The upstream collection (https://github.com/Shubhamsaboo/awesome-llm-apps, Apache-2.0, the
same license as OmniRouter) is vendored as a *source tree* under
``third_party/awesome-llm-apps/``: every code and documentation file is kept, binary media
(mp4/gif/png/jpg/svg/ico) and package lockfiles are omitted (they are regenerable and stay
available at the pinned upstream commit). Discovering 100+ projects by hand would drift, so
this module *scans* the vendored tree and generates the shipped catalog
``src/omni/data/awesome_apps.yaml``; a test fails if the two disagree.

An "app" for our purposes is a directory that (a) describes itself (``README.md`` in any
case, or a coding-agent ``SKILL.md``) and (b) directly contains runnable code or a manifest
(``requirements.txt`` / ``pyproject.toml`` / ``package.json`` / a code file / ``agent.md``).
Grouping directories that only link to children (the crash-course module indexes) therefore
drop out, while real sub-apps stay listed. Providers, capabilities and the suggested step
kind are keyword heuristics over the README, path and dependency names: they exist to seed
workloads (see ``omni.apps.export``), not as facts about the app, and they are deliberately
simple enough to audit in this file.
"""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

UPSTREAM_REPO = "https://github.com/Shubhamsaboo/awesome-llm-apps.git"
# Pinned at vendor time; scripts/vendor_awesome_llm_apps.py refreshes both this and the tree.
DEFAULT_CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "awesome_apps.yaml"
REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_VENDORED_ROOT = REPO_ROOT / "third_party" / "awesome-llm-apps"

CODE_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".cjs", ".mjs", ".sh"}
MANIFEST_NAMES = {"requirements.txt", "pyproject.toml", "package.json"}
# Never vendored (see module docstring): binary media and lockfiles.
VENDOR_SKIP_SUFFIXES = {
    ".mp4",
    ".mov",
    ".gif",
    ".png",
    ".jpg",
    ".jpeg",
    ".svg",
    ".webp",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".mp3",
    ".wav",
    ".lock",
}
VENDOR_SKIP_NAMES = {"pnpm-lock.yaml", "package-lock.json", "yarn.lock"}
VENDOR_MAX_BYTES = 900_000  # also satisfies the pre-commit large-file hook (1024 KiB)

_CATEGORY_BY_TOP = {
    "starter_ai_agents": "starter",
    "advanced_ai_agents": "advanced-agent",
    "advanced_llm_apps": "advanced-app",
    "rag_tutorials": "rag",
    "voice_ai_agents": "voice",
    "mcp_ai_agents": "mcp",
    "generative_ui_agents": "generative-ui",
    "agent_skills": "agent-skill",
    "always_on_agents": "always-on",
    "ai_agent_framework_crash_course": "crash-course",
    "plugins": "plugin",
}

# keyword (lowercase, substring) -> provider label
_PROVIDER_KEYWORDS = {
    "openai": "openai",
    "anthropic": "anthropic",
    "claude": "anthropic",
    "gemini": "google",
    "google": "google",
    "groq": "groq",
    "together": "together",
    "deepseek": "deepseek",
    "ollama": "ollama",
    "mistral": "mistral",
    "grok": "xai",
    "xai": "xai",
    "perplexity": "perplexity",
    "cohere": "cohere",
    "fireworks": "fireworks",
    "openrouter": "openrouter",
    "qwen": "alibaba",
}
# capability -> keywords (any hit in title+description+path+deps tags it)
_CAPABILITY_KEYWORDS = {
    "rag": ("rag", "retrieval", "embedding", "vector", "knowledge graph"),
    "tools": ("tool", "mcp", "function call"),
    "vision": ("vision", "image", "multimodal", "video", "screenshot", "photo"),
    "voice": ("voice", "audio", "speech", "podcast", "music", "song"),
    "multi_agent": ("multi-agent", "multi_agent", "agent team", "panel", "mixture", "orchestrat"),
    "structured_output": ("json", "structured output", "schema", "pydantic"),
}


class AppsError(ValueError):
    """Invalid catalog file or unknown app reference."""


class AwesomeApp(BaseModel):
    model_config = ConfigDict(extra="forbid")

    app_id: str = Field(min_length=1)
    path: str = Field(min_length=1)  # posix path relative to the vendored root
    category: str = Field(min_length=1)
    title: str
    description: str = ""
    entrypoints: list[str] = Field(default_factory=list)
    manifests: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    providers: list[str] = Field(default_factory=list)
    capabilities: list[str] = Field(default_factory=list)
    suggested_step_kind: str = "chat"  # workload fingerprint hint: chat | first_turn | tool_step
    upstream_url: str = Field(min_length=1)


class AppsCatalogFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: int = 1
    source: dict[str, Any] = Field(default_factory=dict)
    apps: list[AwesomeApp]

    def all(self) -> list[AwesomeApp]:
        return list(self.apps)


def slugify_app_id(relative_path: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", relative_path.lower()).strip("-")
    return slug


def vendorable(path: Path, size: int) -> bool:
    """True if ``path`` (in the upstream tree) belongs in the vendored source snapshot."""
    return (
        path.suffix.lower() not in VENDOR_SKIP_SUFFIXES
        and path.name not in VENDOR_SKIP_NAMES
        and size <= VENDOR_MAX_BYTES
    )


def _title_and_description(
    readme: Path | None, skill: Path | None, fallback: str
) -> tuple[str, str]:
    text = ""
    for source in (readme, skill):
        if source is not None:
            text = source.read_text(encoding="utf-8", errors="ignore")
            break
    title = ""
    description = ""
    lines = text.splitlines()
    heading_at = -1
    for i, line in enumerate(lines[:60]):
        m = re.match(r"#\s+(.+?)\s*#*\s*$", line)
        if m and not line.startswith("##"):
            title = re.sub(r"^\W+|\s+$", "", m.group(1)).strip(" *`")
            heading_at = i
            break
    if not title or len(title) < 4 or title.lower() in {"or", "name", "readme"}:
        # Heading was a fragment ("... or ...", a table header) -- humanise the directory.
        title = re.sub(r"[-_]+", " ", fallback).strip().title()
    block: list[str] = []
    for line in lines[heading_at + 1 :]:
        stripped = line.strip()
        if not stripped:
            if block:
                break
            continue
        if stripped.startswith(("<", "![", "|", "```", "---")):
            continue
        if stripped.startswith("#"):
            break
        block.append(stripped)
        if len(" ".join(block)) > 280:
            break
    description = re.sub(r"\s+", " ", " ".join(block)).strip()
    if not description:
        # Badge-first READMEs put prose further down; take the first long prose line.
        for line in lines[:80]:
            s = line.strip()
            if len(s) > 40 and not s.startswith(("<", "![", "|", "#", "-", "*", "`", ">")):
                description = re.sub(r"\s+", " ", s).strip()
                break
    if len(description) > 300:
        description = description[:297].rstrip() + "..."
    return title[:160], description


def _dependencies(directory: Path, manifests: list[str]) -> list[str]:
    names: set[str] = set()
    for name in manifests:
        path = directory / name
        try:
            if name == "requirements.txt":
                for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = raw.split("#", 1)[0].strip()
                    if not line or line.startswith("-"):
                        continue
                    dep = re.split(r"[<>=!~;\[\s]", line, maxsplit=1)[0].strip().lower()
                    if dep:
                        names.add(dep)
            elif name == "pyproject.toml":
                data = tomllib.loads(path.read_text(encoding="utf-8", errors="ignore"))
                for dep in data.get("project", {}).get("dependencies", []) or []:
                    dep_name = re.split(r"[<>=!~;\[\s]", str(dep), maxsplit=1)[0].strip().lower()
                    if dep_name:
                        names.add(dep_name)
            elif name == "package.json":
                data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
                for section in ("dependencies", "devDependencies"):
                    names.update(str(k).lower() for k in (data.get(section) or {}))
        except (OSError, ValueError, tomllib.TOMLDecodeError):
            continue
    return sorted(names)


def scan_tree(root: Path) -> list[AwesomeApp]:
    """Discover apps under a vendored tree root (deterministic order)."""
    root = Path(root)
    apps: list[AwesomeApp] = []
    for directory in sorted(p for p in root.rglob("*") if p.is_dir()):
        relative = directory.relative_to(root)
        if relative.parts and relative.parts[0] == "docs":
            continue
        children = sorted(directory.iterdir())
        names = {c.name for c in children if c.is_file()}
        lower_names = {n.lower() for n in names}
        readme = next((directory / n for n in names if n.lower() == "readme.md"), None)
        skill = directory / "SKILL.md" if "SKILL.md" in names else None
        manifests = sorted(names & MANIFEST_NAMES)
        entrypoints = sorted(
            c.name for c in children if c.is_file() and c.suffix.lower() in CODE_SUFFIXES
        )[:20]
        if not entrypoints and (directory / "scripts").is_dir():
            entrypoints = sorted(
                f"scripts/{c.name}"
                for c in (directory / "scripts").iterdir()
                if c.is_file() and c.suffix.lower() in CODE_SUFFIXES
            )[:10]
        has_code = bool(entrypoints) or "agent.md" in lower_names
        if not (readme is not None or skill is not None):
            continue
        if not (manifests or has_code or skill is not None):
            continue
        posix = relative.as_posix()
        title, description = _title_and_description(readme, skill, directory.name)
        dependencies = _dependencies(directory, manifests)
        haystack = " ".join([title, description, posix, " ".join(dependencies)]).lower()
        providers = sorted({label for kw, label in _PROVIDER_KEYWORDS.items() if kw in haystack})
        capabilities = sorted(
            cap for cap, kws in _CAPABILITY_KEYWORDS.items() if any(kw in haystack for kw in kws)
        )
        step_kind = "chat"
        if "tools" in capabilities and "multi_agent" not in capabilities:
            step_kind = "first_turn"
        if "tools" in capabilities and "multi_agent" in capabilities:
            step_kind = "tool_step"
        apps.append(
            AwesomeApp(
                app_id=slugify_app_id(posix),
                path=posix,
                category=_category_for_top(relative.parts[0]),
                title=title,
                description=description,
                entrypoints=entrypoints,
                manifests=manifests,
                dependencies=dependencies,
                providers=providers,
                capabilities=capabilities,
                suggested_step_kind=step_kind,
                upstream_url=f"https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/{posix}",
            )
        )
    apps.sort(key=lambda a: a.app_id)
    return apps


def _category_for_top(top: str) -> str:
    return _CATEGORY_BY_TOP.get(top, top.replace("_", "-"))


def load_catalog(path: Path | str = DEFAULT_CATALOG_PATH) -> AppsCatalogFile:
    """Parse and validate the shipped apps catalog YAML."""
    path = Path(path)
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise AppsError(f"apps catalog not found: {path}") from e
    except yaml.YAMLError as e:
        raise AppsError(f"{path}: not valid YAML: {e}") from e
    try:
        parsed = AppsCatalogFile.model_validate(raw)
    except ValidationError as e:
        raise AppsError(f"{path}: {e}") from e
    seen: set[str] = set()
    for app in parsed.apps:
        if app.app_id in seen:
            raise AppsError(f"{path}: duplicate app_id {app.app_id!r}")
        seen.add(app.app_id)
    return parsed


def write_catalog(apps: list[AwesomeApp], source: dict[str, Any], path: Path) -> None:
    """Write the catalog YAML (used by scripts/vendor_awesome_llm_apps.py)."""
    payload = {
        "version": 1,
        "source": source,
        "apps": [a.model_dump() for a in apps],
    }
    header = (
        "# Vendored awesome-llm-apps projects, generated by scanning third_party/awesome-llm-apps\n"
        "# (omni.apps.registry.scan_tree). Regenerate with scripts/vendor_awesome_llm_apps.py;\n"
        "# a test fails when this file and the vendored tree disagree.\n"
        "# See docs/awesome-llm-apps.md.\n"
    )
    text = yaml.safe_dump(payload, allow_unicode=True, sort_keys=False, width=120)
    Path(path).write_text(header + text, encoding="utf-8")


def find_apps(
    apps: list[AwesomeApp],
    category: str | None = None,
    search: str | None = None,
) -> list[AwesomeApp]:
    needle = search.lower() if search else None
    out = []
    for app in apps:
        if category and app.category != category:
            continue
        if (
            needle
            and needle
            not in " ".join(
                [app.app_id, app.title, app.description, app.path, " ".join(app.capabilities)]
            ).lower()
        ):
            continue
        out.append(app)
    return out


def get_app(apps: list[AwesomeApp], ref: str) -> AwesomeApp:
    """Resolve an app by slug id or by its vendored relative path."""
    for app in apps:
        if ref in (app.app_id, app.path):
            return app
    raise AppsError(f"unknown app {ref!r} (omni apps list)")
