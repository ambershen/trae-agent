# Copyright (c) 2025 ByteDance Ltd. and/or its affiliates
# SPDX-License-Identifier: MIT

"""Grok provider configuration."""

import openai

from trae_agent.utils.config import ModelConfig
from trae_agent.utils.llm_clients.openai_compatible_base import (
    OpenAICompatibleClient,
    ProviderConfig,
)


class GrokProvider(ProviderConfig):
    """Grok provider configuration."""

    def create_client(
        self, api_key: str, base_url: str | None, api_version: str | None
    ) -> openai.OpenAI:
        """Create OpenAI client with Grok base URL."""
        return openai.OpenAI(api_key=api_key, base_url=base_url)

    def get_service_name(self) -> str:
        """Get the service name for retry logging."""
        return "Grok"

    def get_provider_name(self) -> str:
        """Get the provider name for trajectory recording."""
        return "grok"

    def get_extra_headers(self) -> dict[str, str]:
        """Get Grok-specific headers (none needed)."""
        return {}

    def supports_tool_calling(self, model_name: str) -> bool:
        """Check if the model supports tool calling."""
        # Grok models generally support tool calling
        # Known Grok models: grok-beta, grok-vision-beta
        return True


class GrokClient(OpenAICompatibleClient):
    """Grok client wrapper that maintains compatibility while using the new architecture."""

    def __init__(self, model_config: ModelConfig):
        if (
            model_config.model_provider.base_url is None
            or model_config.model_provider.base_url == ""
        ):
            model_config.model_provider.base_url = "https://api.x.ai/v1"
        super().__init__(model_config, GrokProvider())