import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from trae_agent.agent.agent_basics import AgentError
from trae_agent.agent.trae_agent import TraeAgent
from trae_agent.utils.config import ModelConfig, ModelProvider, TraeAgentConfig


def _make_config() -> TraeAgentConfig:
    model = ModelConfig(
        model="gpt-4o",
        model_provider=ModelProvider(api_key="test", provider="openai"),
        max_tokens=256,
        temperature=0.0,
        top_p=1.0,
        top_k=1,
        parallel_tool_calls=False,
        max_retries=0,
    )
    return TraeAgentConfig(
        allow_mcp_servers=[],
        mcp_servers_config={},
        max_steps=1,
        model=model,
        tools=["task_done"],
        enable_lakeview=False,
    )


class TestTraeAgentPromptSkills(unittest.TestCase):
    @patch("trae_agent.agent.base_agent.LLMClient")
    def test_prompt_includes_available_skills(self, _mock_llm_client):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            skill_dir = root / ".trae" / "skills" / "example-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: example-skill\ndescription: Does a thing\n---\n\n# Body\n",
                encoding="utf-8",
            )

            agent = TraeAgent(_make_config())
            agent.new_task("t", extra_args={"project_path": str(root), "issue": "x"})
            system_prompt = agent.initial_messages[0].content or ""
            self.assertIn("<available_skills>", system_prompt)
            self.assertIn("example-skill", system_prompt)

    @patch("trae_agent.agent.base_agent.LLMClient")
    def test_prompt_includes_invoked_skills_when_requested(self, _mock_llm_client):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            skill_dir = root / ".trae" / "skills" / "example-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: example-skill\ndescription: Does a thing\n---\n\n# Instructions\nDo it.\n",
                encoding="utf-8",
            )

            agent = TraeAgent(_make_config(), skills="example-skill")
            agent.new_task("t", extra_args={"project_path": str(root), "issue": "x"})
            system_prompt = agent.initial_messages[0].content or ""
            self.assertIn("<invoked_skills>", system_prompt)
            self.assertIn("# Instructions", system_prompt)

    @patch("trae_agent.agent.base_agent.LLMClient")
    def test_unknown_skill_raises(self, _mock_llm_client):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            agent = TraeAgent(_make_config(), skills="missing-skill")
            with self.assertRaises(AgentError):
                agent.new_task("t", extra_args={"project_path": str(root), "issue": "x"})


if __name__ == "__main__":
    unittest.main()
