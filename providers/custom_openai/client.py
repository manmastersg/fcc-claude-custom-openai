"""Custom OpenAI-compatible provider (generic, configurable base URL)."""

from __future__ import annotations

from typing import Any

from providers.base import ProviderConfig
from providers.openai_compat import OpenAIChatTransport

from .request import build_request_body


class CustomOpenAIProvider(OpenAIChatTransport):
    """Generic OpenAI-compatible chat completions provider.

    Reads base URL and API key from env vars:

        CUSTOM_OPENAI_BASE_URL=https://api.kilo.chat/v1
        CUSTOM_OPENAI_API_KEY=sk-...
    """

    def __init__(self, config: ProviderConfig):
        super().__init__(
            config,
            provider_name="CUSTOM_OPENAI",
            base_url=config.base_url,
            api_key=config.api_key,
        )

    def _build_request_body(
        self, request: Any, thinking_enabled: bool | None = None
    ) -> dict:
        return build_request_body(
            request,
            thinking_enabled=self._is_thinking_enabled(request, thinking_enabled),
        )
