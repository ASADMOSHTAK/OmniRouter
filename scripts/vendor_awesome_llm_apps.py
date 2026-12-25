"""Refresh the vendored awesome-llm-apps snapshot and the shipped apps catalog.

Usage (from the repo root, with the project environment active):

    uv run python scripts/vendor_awesome_llm_apps.py --source /path/to/awesome-llm-apps
    uv run python scripts/vendor_awesome_llm_apps.py            # clones HEAD to a temp dir

Copies the upstream *source* tree into ``third_party/awesome-llm-apps/`` (binary media and
lockfiles omitted, up to VENDOR_MAX_BYTES per file — the same rule enforced by
``omni.apps.registry.vendorable``), then regenerates ``src/omni/data/awesome_apps.yaml``
from the fresh tree and stamps it with the upstream commit. See docs/awesome-llm-apps.md.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from omni.apps.registry import (  # noqa: E402
    DEFAULT_CATALOG_PATH,
    DEFAULT_VENDORED_ROOT,
    UPSTREAM_REPO,
    scan_tree,
    vendorable,
    write_catalog,
)


def _commit_of(source: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def refresh(source: Path, dest: Path) -> tuple[int, int]:
    if dest.exists():
        shutil.rmtree(dest)
    kept = skipped = 0
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if ".git" in relative.parts or not path.is_file():
            continue
        if not vendorable(path, path.stat().st_size):
            skipped += 1
            continue
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        kept += 1
    return kept, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="existing clone to vendor from")
    parser.add_argument("--url", default=UPSTREAM_REPO, help="clone URL when --source is omitted")
    parser.add_argument("--dest", type=Path, default=DEFAULT_VENDORED_ROOT)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG_PATH)
    args = parser.parse_args()

    source = args.source
    temp_dir: tempfile.TemporaryDirectory[str] | None = None
    if source is None:
        temp_dir = tempfile.TemporaryDirectory(prefix="awesome-llm-apps-")
        source = Path(temp_dir.name) / "tree"
        subprocess.run(["git", "clone", "--depth", "1", args.url, str(source)], check=True)
    try:
        commit = _commit_of(source)
        kept, skipped = refresh(source, args.dest)
        apps = scan_tree(args.dest)
        write_catalog(
            apps,
            {
                "repo": UPSTREAM_REPO,
                "commit": commit,
                "license": "Apache-2.0",
                "note": "Binary media and lockfiles omitted; see docs/awesome-llm-apps.md",
            },
            args.catalog,
        )
    finally:
        if temp_dir is not None:
            temp_dir.cleanup()
    print(f"vendored {kept} files ({skipped} media/lockfile/oversize omitted) -> {args.dest}")
    print(f"catalog: {len(apps)} apps at upstream commit {commit} -> {args.catalog}")


if __name__ == "__main__":
    main()
