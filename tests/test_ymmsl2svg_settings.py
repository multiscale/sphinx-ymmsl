"""Tests for the ymmsl2svg_settings configuration value."""

from pathlib import Path

import ymmsl2svg
from sphinx.application import Sphinx


def test_settings_are_applied(tmp_path: Path) -> None:
    default_width = ymmsl2svg.settings.component_width
    (tmp_path / "conf.py").write_text(
        'extensions = ["sphinx_ymmsl"]\nymmsl2svg_settings = {"component_width": 250}\n'
    )
    try:
        Sphinx(tmp_path, tmp_path, tmp_path / "_build", tmp_path / "_doctrees", "html")
        assert ymmsl2svg.settings.component_width == 250
    finally:
        ymmsl2svg.settings.component_width = default_width
