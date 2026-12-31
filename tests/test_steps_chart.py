import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"
CHARTS = sorted((ROOT / "assets").glob("steps-*.svg"))
# Task success per policy, from ads-agent-post-training-lab/REPORT.md.
REPORTED = ("20%", "63%", "30%", "74%", "73%", "67%", "100%")


class StepsChartTests(unittest.TestCase):
    def test_every_layout_exists_in_both_palettes(self):
        names = {path.name for path in CHARTS}
        expected = {f"steps-{layout}-{theme}.svg" for layout in ("wide", "medium", "narrow") for theme in ("light", "dark")}
        self.assertEqual(names, expected)

    def test_each_chart_describes_itself_with_every_reported_number(self):
        for path in CHARTS:
            with self.subTest(chart=path.name):
                root = ET.parse(path).getroot()
                self.assertTrue(root.findtext(f"{SVG}title"))
                described = root.findtext(f"{SVG}desc")
                for value in REPORTED:
                    self.assertIn(value, described)

    def test_each_chart_loads_nothing_from_outside_itself(self):
        for path in CHARTS:
            with self.subTest(chart=path.name):
                text = path.read_text(encoding="utf-8")
                root = ET.fromstring(text)
                self.assertIsNone(root.find(f".//{SVG}image"))
                self.assertIsNone(root.find(f".//{SVG}script"))
                for node in root.iter():
                    for name, value in node.attrib.items():
                        if name.endswith("href"):
                            self.assertTrue(value.startswith("#"), value)
                self.assertNotRegex(text, r"url\(\s*['\"]?(?!#)")
                self.assertNotIn("@import", text)

    def test_each_chart_stands_still_for_reduced_motion(self):
        for path in CHARTS:
            with self.subTest(chart=path.name):
                style = ET.parse(path).getroot().findtext(f"{SVG}style")
                self.assertRegex(style, r"prefers-reduced-motion:\s*reduce\)\{[^}]*animation:none")
                self.assertNotIn("infinite", style)

    def test_readme_shows_every_chart_file(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for path in CHARTS:
            with self.subTest(chart=path.name):
                self.assertEqual(len(re.findall(re.escape(f"assets/{path.name}"), readme)), 1)


if __name__ == "__main__":
    unittest.main()
