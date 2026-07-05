"""LLM provider abstraction.

The default :class:`RuleBasedLLMProvider` is a deterministic, safety-first
assistant that runs with no external credentials — it greets, continues
onboarding, redirects out-of-scope requests, escalates emergencies, and answers
general health questions with the required disclaimers. Configuring
``llm_provider=anthropic`` with an API key swaps in a real model behind the same
interface.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from app.ai import safety
from app.core.config import Settings
from app.core.constants import Confidence, MessageRole, Urgency
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class ChatTurn:
    role: MessageRole
    content: str


@dataclass(frozen=True, slots=True)
class LLMResult:
    content: str
    model: str
    confidence: Confidence = Confidence.MEDIUM
    urgency: Urgency = Urgency.ROUTINE
    tools_used: list[str] = field(default_factory=list)


class LLMProvider(Protocol):
    async def complete(self, *, system_prompt: str, history: list[ChatTurn]) -> LLMResult: ...


class RuleBasedLLMProvider:
    """Deterministic, guardrail-first assistant (default provider)."""

    model_name = "wellio-rule-based-v1"

    async def complete(self, *, system_prompt: str, history: list[ChatTurn]) -> LLMResult:
        last_user = next(
            (turn.content for turn in reversed(history) if turn.role is MessageRole.USER),
            "",
        )

        if safety.detect_emergency(last_user):
            return LLMResult(
                content=safety.EMERGENCY_GUIDANCE,
                model=self.model_name,
                confidence=Confidence.HIGH,
                urgency=Urgency.EMERGENCY,
            )

        if safety.is_out_of_scope(last_user):
            return LLMResult(
                content=(
                    "I'm Wellio, your personal health assistant, so I can only help "
                    "with health, medical, nutrition, lifestyle, and wellness topics. "
                    "Is there something about your health I can help you with?"
                ),
                model=self.model_name,
                confidence=Confidence.HIGH,
            )

        is_first = not any(turn.role is MessageRole.USER for turn in history[:-1])
        if is_first and not last_user.strip():
            body = (
                "Welcome to Wellio. I'm here to help you understand and manage your "
                "health over time. To get started, which country do you currently "
                "live in? This helps me tailor units, guidelines, and recommendations."
            )
        else:
            body = (
                "Thanks for sharing that. Based on general health information — not a "
                "diagnosis — here's how I can help:\n\n"
                "- I can note this in your Health Passport so future answers consider it.\n"
                "- If you have related lab reports or imaging, uploading them lets me "
                "give more specific, trend-aware guidance.\n"
                "- If symptoms are new, severe, or getting worse, please consider "
                "seeing a healthcare professional.\n\n"
                "Would you like me to record this, set a reminder, or look at any "
                "reports you have? (Confidence: medium — general guidance only.)"
            )

        return LLMResult(content=body, model=self.model_name, confidence=Confidence.MEDIUM)


class AnthropicLLMProvider:
    """Real-model provider backed by the Anthropic Messages API.

    Imported lazily so the ``anthropic`` package is only required when this
    provider is actually configured.
    """

    def __init__(self, *, api_key: str, model: str) -> None:
        from anthropic import AsyncAnthropic

        self._client = AsyncAnthropic(api_key=api_key)
        self.model_name = model

    async def complete(self, *, system_prompt: str, history: list[ChatTurn]) -> LLMResult:
        last_user = next(
            (turn.content for turn in reversed(history) if turn.role is MessageRole.USER),
            "",
        )
        messages = [
            {
                "role": "assistant" if t.role is MessageRole.ASSISTANT else "user",
                "content": t.content,
            }
            for t in history
            if t.role in (MessageRole.USER, MessageRole.ASSISTANT)
        ]
        response = await self._client.messages.create(
            model=self.model_name,
            system=system_prompt,
            max_tokens=1024,
            messages=messages,
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return LLMResult(
            content=text,
            model=self.model_name,
            urgency=safety.emergency_urgency(last_user),
        )


class OpenAILLMProvider:
    """Real-model provider backed by the OpenAI Chat Completions API.

    Imported lazily so the ``openai`` package is only required when this provider
    is actually configured. ``base_url`` may point at a compatible endpoint
    (Azure OpenAI, a gateway, or a self-hosted proxy).
    """

    def __init__(self, *, api_key: str, model: str, base_url: str | None = None) -> None:
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model

    async def complete(self, *, system_prompt: str, history: list[ChatTurn]) -> LLMResult:
        last_user = next(
            (turn.content for turn in reversed(history) if turn.role is MessageRole.USER),
            "",
        )
        # Typed as Any so this compiles whether or not the openai SDK (which
        # ships precise message param types) is installed in the current env.
        messages: list[Any] = [{"role": "system", "content": system_prompt}]
        messages.extend(
            {
                "role": "assistant" if t.role is MessageRole.ASSISTANT else "user",
                "content": t.content,
            }
            for t in history
            if t.role in (MessageRole.USER, MessageRole.ASSISTANT)
        )
        response = await self._client.chat.completions.create(
            model=self.model_name,
            messages=messages,
        )
        text = response.choices[0].message.content or ""
        return LLMResult(
            content=text,
            model=self.model_name,
            urgency=safety.emergency_urgency(last_user),
        )


def build_llm_provider(settings: Settings) -> LLMProvider:
    """Construct the configured LLM provider, falling back to rule-based."""
    if settings.llm_provider == "anthropic" and settings.anthropic_api_key:
        try:
            return AnthropicLLMProvider(
                api_key=settings.anthropic_api_key, model=settings.llm_model
            )
        except ImportError:
            logger.warning("anthropic_sdk_missing_falling_back_to_rule_based")
    elif settings.llm_provider == "openai" and settings.openai_api_key:
        try:
            return OpenAILLMProvider(
                api_key=settings.openai_api_key,
                model=settings.llm_model,
                base_url=settings.openai_base_url,
            )
        except ImportError:
            logger.warning("openai_sdk_missing_falling_back_to_rule_based")
    return RuleBasedLLMProvider()
