"""Chat orchestration service (FR-011).

Owns the request flow from the backend spec: retrieve the Health Passport,
assemble the system prompt and recent history, run safety guardrails, call the
LLM provider, persist both messages, and record an insight when an emergency is
detected. The service never talks to the LLM API directly — it goes through the
:class:`LLMProvider` integration.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.prompt import build_system_prompt
from app.core.config import Settings
from app.core.constants import Confidence, MessageRole, Urgency
from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.database.models.conversation import Conversation, Message
from app.database.models.insight import AiInsight
from app.database.models.user import User
from app.integrations.llm import ChatTurn, LLMProvider, build_llm_provider
from app.repositories.conversation import ConversationRepository, MessageRepository
from app.schemas.chat import ConversationCreate
from app.services.health import HealthService

logger = get_logger(__name__)

_HISTORY_LIMIT = 20


class ChatService:
    def __init__(
        self, session: AsyncSession, settings: Settings, llm: LLMProvider | None = None
    ) -> None:
        self._session = session
        self._settings = settings
        self._conversations = ConversationRepository(session)
        self._messages = MessageRepository(session)
        self._health = HealthService(session)
        self._llm = llm or build_llm_provider(settings)

    async def list_conversations(self, user: User) -> list[Conversation]:
        return await self._conversations.list_for_user(user.id)

    async def create_conversation(self, user: User, payload: ConversationCreate) -> Conversation:
        conversation = Conversation(user_id=user.id)
        if payload.title:
            conversation.title = payload.title
        await self._conversations.add(conversation)
        await self._session.refresh(conversation, attribute_names=["created_at", "updated_at"])
        return conversation

    async def get_conversation(
        self, conversation_id: uuid.UUID, user: User, *, with_messages: bool = False
    ) -> Conversation:
        conversation = await self._conversations.get_owned(
            conversation_id, user.id, with_messages=with_messages
        )
        if conversation is None:
            raise NotFoundError("Conversation not found.")
        return conversation

    async def delete_conversation(self, conversation_id: uuid.UUID, user: User) -> None:
        conversation = await self.get_conversation(conversation_id, user)
        conversation.deleted_at = datetime.now(UTC)
        await self._session.flush()

    async def send_message(
        self, conversation_id: uuid.UUID, user: User, content: str
    ) -> tuple[Message, Message, Confidence, Urgency]:
        conversation = await self.get_conversation(conversation_id, user)

        user_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.USER,
            content=content,
        )
        self._session.add(user_message)
        await self._session.flush()

        passport = await self._health.get_or_create_passport(user)
        system_prompt = build_system_prompt(
            user_name=user.full_name.split(" ")[0] or user.full_name,
            passport_summary=self._health.summarize(passport) or None,
        )
        history = await self._build_history(conversation.id)

        result = await self._llm.complete(system_prompt=system_prompt, history=history)

        assistant_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.ASSISTANT,
            content=result.content,
            model=result.model,
            meta={
                "confidence": result.confidence.value,
                "urgency": result.urgency.value,
                "tools_used": result.tools_used,
            },
        )
        self._session.add(assistant_message)

        if result.urgency is Urgency.EMERGENCY:
            self._session.add(
                AiInsight(
                    user_id=user.id,
                    insight="Possible emergency detected in conversation — user advised "
                    "to seek immediate care.",
                    confidence=Confidence.HIGH,
                    urgency=Urgency.EMERGENCY,
                    generated_at=datetime.now(UTC),
                )
            )
            logger.warning("emergency_detected", user_id=str(user.id))

        # Touch the conversation so it sorts to the top of the list.
        conversation.updated_at = datetime.now(UTC)
        await self._session.flush()
        await self._session.refresh(user_message, attribute_names=["created_at"])
        await self._session.refresh(assistant_message, attribute_names=["created_at"])
        return user_message, assistant_message, result.confidence, result.urgency

    async def _build_history(self, conversation_id: uuid.UUID) -> list[ChatTurn]:
        messages = await self._messages.recent_for_conversation(
            conversation_id, limit=_HISTORY_LIMIT
        )
        return [ChatTurn(role=m.role, content=m.content) for m in messages]
