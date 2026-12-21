"""Sphinx extension to generate documentation from yMMSL files."""

# See https://www.sphinx-doc.org/en/master/development/tutorials/extending_syntax.html

import importlib.metadata
from pathlib import Path

import ymmsl2svg
from docutils import nodes
from myst_parser.parsers.sphinx_ import MystParser
from sphinx.application import Sphinx
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective, new_document
from sphinx.util.typing import ExtensionMetadata

from .ymmsl_to_markdown import ymmsl_to_markdown

logger = logging.getLogger(__name__)


class YmmslDirective(SphinxDirective):
    """Sphinx directive to generate documentation for all models and components in a
    yMMSL file.
    """

    required_arguments = 1  # ymmsl file name

    def run(self) -> list[nodes.Node]:
        """Process yMMSL file and generate corresponding node list"""
        filename = self.arguments[0]
        logger.info("Generating documentation from ymmsl file: %s", filename)

        srcdir = Path(self.env.srcdir)
        # The ymmsl2svg diagrams are saved in the build cache, not the source directory
        svg_dir = Path(self.env.doctreedir) / "ymmsl"
        markdown = ymmsl_to_markdown(srcdir / filename, svg_dir, srcdir)

        # Use myst_parser for generated markdown. Adapted from sphinx-autodoc2
        # https://github.com/sphinx-extensions2/sphinx-autodoc2/blob/main/src/autodoc2/sphinx/docstring.py
        document = new_document(filename, self.state.document.settings)
        parser = MystParser()
        parser.parse(markdown, document)

        self.env.note_dependency(filename)
        return document.children


def setup(app: Sphinx) -> ExtensionMetadata:
    """Setup sphinx extension."""
    app.add_directive("ymmsl", YmmslDirective)

    app.add_config_value(
        "ymmsl2svg_settings",
        default={},
        rebuild="env",
        types=dict,
        description="Dictionary of ymmsl2svg.settings overrides.",
    )

    # Apply ymmsl2svg.settings overrides
    for key, value in app.config.ymmsl2svg_settings.items():
        if hasattr(ymmsl2svg.settings, key):
            setattr(ymmsl2svg.settings, key, value)
        else:
            logger.warning(
                "ymmsl2svg.settings has no %s setting, please update your conf.py", key
            )

    # We need myst_parser to process the markdown we generate
    app.setup_extension("myst_parser")

    return {
        "version": importlib.metadata.version("sphinx_ymmsl"),
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
