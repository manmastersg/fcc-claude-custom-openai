"""Custom OpenAI-compatible provider adapter.

Lets you plug in any OpenAI-compatible chat completions endpoint
(e.g. Kilo, Together, Perplexity, etc.) via env vars:

    CUSTOM_OPENAI_BASE_URL=https://api.kilo.chat/v1
    CUSTOM_OPENAI_API_KEY=sk-...

"""

from .client import CustomOpenAIProvider

__all__ = ["CustomOpenAIProvider"]
