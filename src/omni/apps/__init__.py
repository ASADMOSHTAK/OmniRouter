"""Vendored awesome-llm-apps projects as OmniRouter workloads (docs/awesome-llm-apps.md)."""

from omni.apps.export import app_tag_for, app_to_request, apps_to_jsonl, workload_hint
from omni.apps.registry import (
    DEFAULT_CATALOG_PATH,
    DEFAULT_VENDORED_ROOT,
    AppsCatalogFile,
    AppsError,
    AwesomeApp,
    find_apps,
    get_app,
    load_catalog,
    scan_tree,
)

__all__ = [
    "DEFAULT_CATALOG_PATH",
    "DEFAULT_VENDORED_ROOT",
    "AppsCatalogFile",
    "AppsError",
    "AwesomeApp",
    "app_tag_for",
    "app_to_request",
    "apps_to_jsonl",
    "find_apps",
    "get_app",
    "load_catalog",
    "scan_tree",
    "workload_hint",
]
