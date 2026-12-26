"""HireFlow AI centralized, provider-agnostic multi-LLM engine package.

Rules:
- Zero vendor lock-in: all LangChain/LangGraph workflows call `LLMRouter`.
- Zero-budget rule (₹0): `mock` is default; free-tier hosted APIs (Gemini, Groq, NVIDIA)
  are optional and explicitly configured via backend env vars.
- Extensible: call `register_provider()` or `register_openai_compatible_provider()`
  to add new free LLM providers without editing business logic.
- Never log raw resume PII, prompts, or API keys.
"""

from ai_engine.config import AIRouterConfig, AITask, ProviderConfig, TaskRoute
from ai_engine.providers.base import (
    AIConfigurationError,
    AIExecutionRecord,
    AIInvalidOutputError,
    AIProviderError,
    AIProviderUnavailableError,
    AIQuotaExhaustedError,
    AIRateLimitError,
    BaseLLMProvider,
    LLMStructuredResult,
    LLMTextResult,
    ProviderHealth,
    ProviderMetadata,
)
from ai_engine.providers.factory import get_llm_provider
from ai_engine.providers.registry import (
    list_registered_providers,
    register_openai_compatible_provider,
    register_provider,
)
from ai_engine.router import LLMRouter

__all__ = [
    "AIProviderError",
    "AIConfigurationError",
    "AIRateLimitError",
    "AIQuotaExhaustedError",
    "AIProviderUnavailableError",
    "AIInvalidOutputError",
    "AIExecutionRecord",
    "AIRouterConfig",
    "AITask",
    "BaseLLMProvider",
    "LLMRouter",
    "LLMStructuredResult",
    "LLMTextResult",
    "ProviderConfig",
    "ProviderHealth",
    "ProviderMetadata",
    "TaskRoute",
    "get_llm_provider",
    "list_registered_providers",
    "register_openai_compatible_provider",
    "register_provider",
]
