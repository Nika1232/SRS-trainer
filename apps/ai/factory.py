"""Единственная точка, где выбирается провайдер LLM.

Все остальные модули зовут ТОЛЬКО get_provider().
Это позволяет в тестах подменить провайдер одной строкой:

    monkeypatch.setattr("apps.ai.factory.get_provider", lambda: FakeProvider())
"""

from django.conf import settings

from .providers import (
    AIProviderError,
    BaseLLMProvider,
    FakeProvider,
    OpenAICompatibleProvider,
)


def get_provider() -> BaseLLMProvider:
    provider = (getattr(settings, "AI_PROVIDER", "fake") or "fake").lower()

    if provider == "fake":
        return FakeProvider()

    if provider in ("openai", "lmstudio"):
        # Одна реализация, разные значения в .env
        return OpenAICompatibleProvider(
            base_url=getattr(settings, "AI_BASE_URL", ""),
            api_key=getattr(settings, "AI_API_KEY", ""),
            model=getattr(settings, "AI_MODEL", ""),
            timeout=float(getattr(settings, "AI_TIMEOUT", 60)),
        )

    raise AIProviderError(
        f"Неизвестный AI_PROVIDER={provider!r}. "
        f"Допустимо: fake, openai, lmstudio"
    )
