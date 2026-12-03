"""README・ワークフロー・assets の間でパスがずれていないことを確認する。"""

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = (ROOT / ".github/workflows/metrics.yml").read_text(encoding="utf-8")


def readme_assets():
    html = re.sub(r"<!--.*?-->", "", (ROOT / "README.md").read_text(encoding="utf-8"), flags=re.S)
    urls = re.findall(r'\b(?:src|srcset)="([^"]+)"', html)
    return {u.removeprefix("./") for u in urls if not u.startswith("https://")}


def asset_files():
    return {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets").rglob("*.svg")}


def workflow_outputs():
    directory = re.search(r"^ +METRICS_DIR: (\S+)$", WORKFLOW, re.M).group(1)
    return {f"{directory}/{name}" for name in re.findall(r"^ +\w+_SVG: (\S+)$", WORKFLOW, re.M)}


class AssetsTest(unittest.TestCase):
    def test_readme_references_exactly_the_assets(self):
        self.assertEqual(readme_assets(), asset_files())

    def test_workflow_generates_exactly_the_metrics(self):
        self.assertEqual(workflow_outputs(), {p for p in asset_files() if p.startswith("assets/metrics/")})

    def test_assets_are_valid_svg(self):
        for path in sorted(asset_files()):
            with self.subTest(path=path):
                self.assertEqual(ET.parse(ROOT / path).getroot().tag, "{http://www.w3.org/2000/svg}svg")


if __name__ == "__main__":
    unittest.main()
