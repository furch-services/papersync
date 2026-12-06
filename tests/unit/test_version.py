import tomllib
from pathlib import Path

from app import __version__

ROOT = Path(__file__).resolve().parents[2]


def test_pyproject_version_matches_app_version():
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert pyproject["project"]["version"] == __version__


def test_changelog_mentions_current_version():
    assert f"## [{__version__}]" in (ROOT / "CHANGELOG.md").read_text()


def test_german_changelog_mentions_current_version():
    """docs-de/changelog.md translates CHANGELOG.md and must be updated on every release."""
    assert f"## [{__version__}]" in (ROOT / "docs-de" / "changelog.md").read_text()
