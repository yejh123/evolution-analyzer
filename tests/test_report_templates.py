"""Validate the shared opening structure of report templates."""

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIRECTORY = REPOSITORY_ROOT / "templates"
EXPECTED_HEADING_PREFIXES = {
    "inspection-report.md": ["## 1. Overview", "## 2. Key concepts"],
    "performance-report.md": [
        "## 1. Overview",
        "## 2. Key concepts",
        "## 3. Main conclusions",
    ],
    "lineage-report.md": [
        "## 1. Overview",
        "## 2. Key concepts",
        "## 3. Overall analysis",
    ],
    "proposal-chains-report.md": [
        "## 1. Overview",
        "## 2. Key concepts",
        "## 3. Overall analysis",
    ],
}


class ReportTemplateStructureTest(unittest.TestCase):
    """Ensure every report starts with the required conceptual progression."""

    def test_required_heading_order(self) -> None:
        """Require Overview, Key concepts, and analysis headings in order."""
        for template_name, expected_headings in EXPECTED_HEADING_PREFIXES.items():
            with self.subTest(template=template_name):
                template_text = (TEMPLATES_DIRECTORY / template_name).read_text()
                top_level_headings = [
                    line
                    for line in template_text.splitlines()
                    if line.startswith("## ")
                ]
                self.assertEqual(
                    top_level_headings[: len(expected_headings)], expected_headings
                )


if __name__ == "__main__":
    unittest.main()
