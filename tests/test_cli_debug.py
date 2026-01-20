import unittest
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from trae_agent.cli import cli


class TestCliDebug(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()

    @patch("trae_agent.cli.resolve_config_file", return_value="test_config.yaml")
    @patch("trae_agent.cli.Config.create")
    @patch("trae_agent.cli.os.path.exists", return_value=True)
    def test_debug_command_success(
        self, mock_exists, mock_config_create, mock_resolve_config_file
    ):
        """Test the debug command with a valid configuration."""
        # Setup mocks
        mock_config = MagicMock()
        mock_config.trae_agent = MagicMock()
        mock_config.trae_agent.model.model_provider.provider = "openai"
        mock_config.trae_agent.model.model_provider.api_key = "sk-test"
        mock_config_create.return_value = mock_config

        result = self.runner.invoke(cli, ["debug"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Debugging Trae Agent...", result.output)
        self.assertIn("Config file found: test_config.yaml", result.output)
        self.assertIn("Config file is valid.", result.output)
        self.assertIn("Provider: openai", result.output)
        self.assertIn("API Key for openai is set.", result.output)

    @patch("trae_agent.cli.resolve_config_file", return_value="test_config.yaml")
    @patch("trae_agent.cli.Config.create")
    @patch("trae_agent.cli.os.path.exists", return_value=True)
    def test_debug_command_no_api_key(
        self, mock_exists, mock_config_create, mock_resolve_config_file
    ):
        """Test the debug command when API key is missing."""
        # Setup mocks
        mock_config = MagicMock()
        mock_config.trae_agent = MagicMock()
        mock_config.trae_agent.model.model_provider.provider = "anthropic"
        mock_config.trae_agent.model.model_provider.api_key = None
        mock_config_create.return_value = mock_config

        result = self.runner.invoke(cli, ["debug"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Debugging Trae Agent...", result.output)
        self.assertIn("Provider: anthropic", result.output)
        self.assertIn("API Key for anthropic is NOT set.", result.output)

    @patch("trae_agent.cli.resolve_config_file", return_value="test_config.yaml")
    @patch("trae_agent.cli.os.path.exists", return_value=False)
    def test_debug_command_no_config(self, mock_exists, mock_resolve_config_file):
        """Test the debug command when config file is missing."""
        result = self.runner.invoke(cli, ["debug"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Debugging Trae Agent...", result.output)
        self.assertIn("Config file not found: test_config.yaml", result.output)

    @patch("trae_agent.cli.resolve_config_file", return_value="test_config.yaml")
    @patch("trae_agent.cli.Config.create", side_effect=Exception("Invalid YAML"))
    @patch("trae_agent.cli.os.path.exists", return_value=True)
    def test_debug_command_invalid_config(
        self, mock_exists, mock_config_create, mock_resolve_config_file
    ):
        """Test the debug command when config file is invalid."""
        result = self.runner.invoke(cli, ["debug"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Debugging Trae Agent...", result.output)
        self.assertIn("Config file found: test_config.yaml", result.output)
        self.assertIn("Error loading config: Invalid YAML", result.output)

if __name__ == "__main__":
    unittest.main()
