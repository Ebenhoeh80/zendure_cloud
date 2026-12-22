#!/usr/bin/env python3
"""Validate release version consistency without performing any public action."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CHANGELOG_NAMES = (
    "CHANGELOG.md",
    "CHANGELOG.de.md",
    "CHANGELOG.fr.md",
    "CHANGELOG.es.md",
)
README_NAMES = (
    "README.md",
    "README.de.md",
    "README.fr.md",
    "README.es.md",
)


def _tag_version(tag: str) -> str:
    if not tag.startswith("v"):
        raise ValueError(f"invalid release tag: {tag}")
    version = tag.removeprefix("v").strip()
    if not version:
        raise ValueError(f"invalid release tag: {tag}")
    return version


def consistency_errors(root: Path, tag: str | None = None) -> list[str]:
    """Return local release consistency errors; never performs a network or write action."""
    errors: list[str] = []

    manifest_path = root / "custom_components" / "zendure_cloud" / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"missing manifest: {manifest_path}"]
    except json.JSONDecodeError as err:
        return [f"invalid manifest JSON: {err}"]

    manifest_version = manifest.get("version")
    if not isinstance(manifest_version, str) or not manifest_version:
        return ["manifest has no valid version"]

    version = manifest_version
    if tag:
        try:
            version = _tag_version(tag)
        except ValueError as err:
            errors.append(str(err))
        if manifest_version != version:
            errors.append(f"manifest version {manifest_version!r} does not match tag v{version}")

    hacs_path = root / "hacs.json"
    try:
        hacs = json.loads(hacs_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append("missing hacs.json")
    except json.JSONDecodeError as err:
        errors.append(f"invalid hacs.json: {err}")
    else:
        if hacs.get("filename") != "zendure_cloud.zip":
            errors.append("hacs.json filename must be zendure_cloud.zip")

    for filename in CHANGELOG_NAMES:
        path = root / filename
        if not path.exists():
            errors.append(f"missing changelog: {filename}")
            continue
        text = path.read_text(encoding="utf-8")
        pattern = r"^## \[" + re.escape(version) + r"\]"
        if not re.search(pattern, text, re.M):
            errors.append(f"{filename} has no section for {version}")

    for filename in README_NAMES:
        path = root / filename
        if not path.exists():
            errors.append(f"missing readme: {filename}")
            continue
        text = path.read_text(encoding="utf-8")
        if "`" + version + "`" not in text:
            errors.append(f"{filename} does not declare release {version}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local release version consistency")
    parser.add_argument("--tag", help="Release tag, for example v1.0.2")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root",
    )
    args = parser.parse_args()

    errors = consistency_errors(args.root, args.tag)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    version = json.loads(
        (args.root / "custom_components" / "zendure_cloud" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )["version"]
    print(f"release consistency OK: manifest and changelogs agree on {version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
