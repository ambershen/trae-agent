import tempfile
import unittest
from pathlib import Path

from trae_agent.skills import discover_skills, render_available_skills_xml


class TestSkillDiscovery(unittest.TestCase):
    def test_discover_skills_finds_valid_skill(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            skill_dir = root / ".trae" / "skills" / "example-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: example-skill\ndescription: Does a thing\n---\n\n# Body\n",
                encoding="utf-8",
            )

            result = discover_skills(root)
            self.assertEqual(len(result.skills), 1)
            self.assertEqual(result.skills[0].name, "example-skill")
            self.assertEqual(result.skills[0].description, "Does a thing")
            self.assertTrue(str(result.skills[0].location).endswith("/.trae/skills/example-skill/SKILL.md"))

    def test_discover_skills_skips_invalid_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            skill_dir = root / ".trae" / "skills" / "bad-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("---\nname: \n---\n", encoding="utf-8")

            result = discover_skills(root)
            self.assertEqual(len(result.skills), 0)
            self.assertTrue(any("Missing or invalid 'name'" in e for e in result.errors))

    def test_render_available_skills_xml(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            skill_dir = root / ".trae" / "skills" / "example-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: example-skill\ndescription: Does a thing\n---\n", encoding="utf-8"
            )

            skills = discover_skills(root).skills
            xml = render_available_skills_xml(skills)
            self.assertIn("<available_skills>", xml)
            self.assertIn("<name>", xml)
            self.assertIn("example-skill", xml)
            self.assertIn("<location>", xml)


if __name__ == "__main__":
    unittest.main()
