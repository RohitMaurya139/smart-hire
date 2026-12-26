from __future__ import annotations

import httpx

from ai_engine.providers.openai_compat import OpenAICompatibleProvider

DEFAULT_GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"


class GroqProvider(OpenAICompatibleProvider):
    """Groq API free-tier adapter using Groq's OpenAI-compatible endpoint.

    Model availability on Groq's free tier changes frequently; always override via
    `GROQ_MODEL` env var after checking https://console.groq.com/docs/models.
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str = DEFAULT_GROQ_MODEL,
        base_url: str = DEFAULT_GROQ_BASE_URL,
        timeout_seconds: float = 30.0,
        structured_output_mode: str = "json_object",
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            name="groq",
            api_key=api_key,
            base_url=base_url or DEFAULT_GROQ_BASE_URL,
            default_model=model or DEFAULT_GROQ_MODEL,
            timeout_seconds=timeout_seconds,
            structured_output_mode=structured_output_mode,
            free_tier_summary=(
                "Groq free tier (~10 RPM / ~100 RPD / ~8K TPM / ~200K TPD baseline; "
                "org-level limits vary by model). Verify in Groq Console."
            ),
            privacy_warning=(
                "Verify Groq data-retention terms before sending any real candidate resumes."
            ),
            commercial_use_allowed_free=False,
            http_client=http_client,
        )
