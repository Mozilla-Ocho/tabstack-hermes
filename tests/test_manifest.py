"""plugin.yaml checks that need no host and no YAML library."""

from __future__ import annotations

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tabstack_hermes" / "plugin.yaml"


def _manifest_list(key: str) -> list[str]:
    """Read a top-level block list of scalars (`key:` then `  - item` lines)."""
    items: list[str] = []
    inside = False
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{key}:"):
            inside = True
            continue
        if inside:
            stripped = line.strip()
            if stripped.startswith("- "):
                items.append(stripped[2:].strip().strip('"').strip("'"))
            elif stripped and not stripped.startswith("#"):
                break
    return items


def test_manifest_declares_the_same_python_dependencies_as_pyproject() -> None:
    """The git install reads python_dependencies from plugin.yaml; pip reads pyproject.toml.

    `hermes plugins install` copies only tabstack_hermes/, so without this declaration
    Hermes installs the plugin without the Tabstack SDK.
    """
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    assert _manifest_list("python_dependencies") == project["dependencies"]


def test_missing_key_message_names_a_command_hermes_has() -> None:
    from tabstack_hermes.errors import MISSING_KEY_ERROR

    assert "hermes config set TABSTACK_API_KEY" in MISSING_KEY_ERROR
    assert "hermes env set" not in MISSING_KEY_ERROR
