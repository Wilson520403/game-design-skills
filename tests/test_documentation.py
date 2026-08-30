#!/usr/bin/env python3
"""Documentation, packaging-data, and repository-structure regression tests."""

import json
import re
import unittest
from pathlib import Path

from game_design_skills_suite.contracts import parse_payload_data, validate_payload


ROOT = Path(__file__).resolve().parents[1]


class TestDocumentationAndPackaging(unittest.TestCase):
    def test_markdown_local_links_exist(self):
        pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
        missing = []
        for path in ROOT.rglob("*.md"):
            if ".git" in path.parts:
                continue
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for match in pattern.finditer(line):
                    target = match.group(1).strip().split()[0].strip("<>")
                    if target.startswith(("http://", "https://", "mailto:", "#")):
                        continue
                    relative = target.split("#", 1)[0]
                    if relative and not (path.parent / relative).resolve().exists():
                        missing.append("{0}:{1} -> {2}".format(path.relative_to(ROOT), line_number, target))
        self.assertEqual(missing, [])

    def test_documented_payload_examples_are_valid(self):
        block_pattern = re.compile(r"```yaml\n(.*?)\n```", re.DOTALL)
        invalid = []
        for path in ROOT.rglob("*.md"):
            if ".git" in path.parts:
                continue
            for block_index, match in enumerate(block_pattern.finditer(path.read_text(encoding="utf-8")), 1):
                block = match.group(1)
                if "payload_type:" not in block:
                    continue
                try:
                    result = validate_payload(parse_payload_data(block))
                except Exception as exc:
                    invalid.append("{0} block {1}: {2}".format(path.relative_to(ROOT), block_index, exc))
                    continue
                if not result["valid"]:
                    invalid.append("{0} block {1}: {2}".format(path.relative_to(ROOT), block_index, result["error"]))
        self.assertEqual(invalid, [])

    def test_reference_manuals_declare_provenance_scope(self):
        manuals = sorted(ROOT.glob("*/references/*.md"))
        self.assertGreaterEqual(len(manuals), 30)
        for path in manuals:
            text = path.read_text(encoding="utf-8")
            self.assertIn("来源与适用范围", text, str(path))
            self.assertIn("SOURCE_PROVENANCE.md", text, str(path))

    def test_markdown_headings_are_unique_within_each_file(self):
        duplicates = []
        for path in ROOT.rglob("*.md"):
            if ".git" in path.parts:
                continue
            headings = []
            in_fence = False
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if not in_fence and re.match(r"^#{1,6}\s+", line):
                    normalized = re.sub(r"\s+", " ", line.lstrip("#").strip().lower())
                    headings.append(normalized)
            repeated = sorted({heading for heading in headings if headings.count(heading) > 1})
            if repeated:
                duplicates.append("{0}: {1}".format(path.relative_to(ROOT), repeated))
        self.assertEqual(duplicates, [])

    def test_lens_data_is_single_structured_source(self):
        package_path = ROOT / "game_design_skills_suite" / "data" / "lenses-data.json"
        lenses = json.loads(package_path.read_text(encoding="utf-8"))
        self.assertEqual([item["id"] for item in lenses], list(range(1, 114)))
        duplicate = ROOT / "art-of-game-design" / "references" / "lenses-data.json"
        self.assertFalse(duplicate.exists(), "Lens data should have one canonical source")

    def test_shared_runtime_package_and_entry_points_exist(self):
        required = [
            ROOT / "game_design_skills_suite" / "__init__.py",
            ROOT / "game_design_skills_suite" / "cli.py",
            ROOT / "game_design_skills_suite" / "contracts.py",
            ROOT / "game_design_suite.py",
            ROOT / "game_design_contracts.py",
        ]
        for path in required:
            self.assertTrue(path.is_file(), str(path))


if __name__ == "__main__":
    unittest.main()
