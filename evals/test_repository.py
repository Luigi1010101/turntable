import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "turntable"


class RepositoryTests(unittest.TestCase):
    def test_skill_frontmatter_and_size(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertEqual("---", lines[0])
        end = lines.index("---", 1)
        frontmatter = lines[1:end]
        keys = [line.split(":", 1)[0] for line in frontmatter if ":" in line]
        self.assertEqual(["name", "description"], keys)
        self.assertEqual("name: turntable", frontmatter[0])
        self.assertGreater(len(frontmatter[1].split(":", 1)[1].strip()), 80)
        self.assertLess(len(lines), 500)
        self.assertIn("Never write `Confidence: verified`", text)
        self.assertIn("## Final Draft Gate", text)

    def test_openai_metadata_matches_skill(self):
        metadata = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertRegex(metadata, r'(?m)^  display_name: "Turntable"$')
        short = re.search(r'(?m)^  short_description: "([^"]+)"$', metadata)
        self.assertIsNotNone(short)
        self.assertGreaterEqual(len(short.group(1)), 25)
        self.assertLessEqual(len(short.group(1)), 64)
        self.assertRegex(metadata, r'(?m)^  default_prompt: ".*\$turntable.*"$')

    def test_required_skill_resources_exist(self):
        self.assertTrue((SKILL_DIR / "references" / "research.md").is_file())
        self.assertTrue((ROOT / "evals" / "cases.json").is_file())


if __name__ == "__main__":
    unittest.main()
