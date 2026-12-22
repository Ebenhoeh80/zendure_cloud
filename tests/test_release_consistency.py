import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "release_consistency.py"

spec = importlib.util.spec_from_file_location("release_consistency", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def _fixture_root(tmp_path: Path, version: str = "1.2.3") -> Path:
    (tmp_path / "custom_components" / "zendure_cloud").mkdir(parents=True)
    (tmp_path / "custom_components" / "zendure_cloud" / "manifest.json").write_text(
        json.dumps({"domain": "zendure_cloud", "version": version}),
        encoding="utf-8",
    )
    (tmp_path / "hacs.json").write_text(
        json.dumps({"filename": "zendure_cloud.zip"}), encoding="utf-8"
    )
    for filename in module.CHANGELOG_NAMES:
        (tmp_path / filename).write_text(
            f"# Changelog\n\n## [{version}] - 2026-12-22\n",
            encoding="utf-8",
        )
    for filename in module.README_NAMES:
        (tmp_path / filename).write_text(
            f"# Zendure Cloud\n\nRelease `{version}` is the stable read-only release.\n",
            encoding="utf-8",
        )
    return tmp_path


def test_current_repository_is_consistent():
    assert module.consistency_errors(ROOT) == []


def test_tag_mismatch_is_reported(tmp_path):
    root = _fixture_root(tmp_path)
    errors = module.consistency_errors(root, "v9.8.7")
    assert any("does not match" in error for error in errors)


def test_missing_changelog_section_is_reported(tmp_path):
    root = _fixture_root(tmp_path)
    (root / "CHANGELOG.fr.md").write_text("# Changelog\n\n## [1.0.0]\n", encoding="utf-8")
    errors = module.consistency_errors(root)
    assert any("CHANGELOG.fr.md" in error for error in errors)


def test_invalid_tag_is_reported(tmp_path):
    root = _fixture_root(tmp_path)
    errors = module.consistency_errors(root, "latest")
    assert any("invalid release tag" in error for error in errors)
