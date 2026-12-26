from __future__ import annotations

import httpx

from ai_engine.providers.openai_compat import OpenAICompatibleProvider

DEFAULT_NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_NVIDIA_MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"


class NvidiaProvider(OpenAICompatibleProvider):
    """NVIDIA NIM free-tier adapter (`build.nvidia.com`, OpenAI-compatible endpoint).

    API keys begin with `nvapi-`. Free tier is rate-limit governed (no auto-billing)
    and intended for development/prototyping (non-commercial use only).
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str = DEFAULT_NVIDIA_MODEL,
        base_url: str = DEFAULT_NVIDIA_BASE_URL,
        timeout_seconds: float = 30.0,
        structured_output_mode: str = "json_object",
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(
            name="nvidia",
            api_key=api_key,
            base_url=base_url or DEFAULT_NVIDIA_BASE_URL,
            default_model=model or DEFAULT_NVIDIA_MODEL,
            timeout_seconds=timeout_seconds,
            structured_output_mode=structured_output_mode,
            free_tier_summary=(
                "NVIDIA build.nvidia.com free tier (~40 RPM baseline; dynamic per model/load). "
                "Personal dev/prototyping only — non-commercial."
            ),
            privacy_warning=(
                "Do NOT send real candidate PII to NVIDIA free trial endpoints; "
                "use synthetic resumes only."
            ),
            commercial_use_allowed_free=False,
            http_client=http_client,
        )
