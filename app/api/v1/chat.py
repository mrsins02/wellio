"""Chat endpoints (FR-011).

Purpose: manage conversations and exchange messages with the Wellio assistant.
Permissions: all endpoints require a valid access token and operate on the
caller's own conversations.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession, SettingsDep
from app.schemas.chat import (
    ConversationCreate,
    ConversationDetail,
    ConversationPublic,
    MessagePublic,
    SendMessageRequest,
    SendMessageResponse,
)
from app.schemas.common import DataResponse, MessageResponse
from app.services.chat import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("", response_model=DataResponse[list[ConversationPublic]], summary="List conversations")
async def list_conversations(
    current_user: CurrentUser, session: DbSession, settings: SettingsDep
) -> DataResponse[list[ConversationPublic]]:
    conversations = await ChatService(session, settings).list_conversations(current_user)
    return DataResponse(data=[ConversationPublic.model_validate(c) for c in conversations])


@router.post(
    "",
    response_model=DataResponse[ConversationPublic],
    status_code=status.HTTP_201_CREATED,
    summary="Create a conversation",
)
async def create_conversation(
    payload: ConversationCreate,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[ConversationPublic]:
    conversation = await ChatService(session, settings).create_conversation(current_user, payload)
    return DataResponse(data=ConversationPublic.model_validate(conversation))


@router.get(
    "/{conversation_id}",
    response_model=DataResponse[ConversationDetail],
    summary="Get a conversation with its messages",
)
async def get_conversation(
    conversation_id: uuid.UUID,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[ConversationDetail]:
    conversation = await ChatService(session, settings).get_conversation(
        conversation_id, current_user, with_messages=True
    )
    detail = ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        archived=conversation.archived,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=[MessagePublic.model_validate(m) for m in conversation.messages],
    )
    return DataResponse(data=detail)


@router.post(
    "/{conversation_id}/messages",
    response_model=DataResponse[SendMessageResponse],
    summary="Send a message and receive the assistant reply",
)
async def send_message(
    conversation_id: uuid.UUID,
    payload: SendMessageRequest,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> DataResponse[SendMessageResponse]:
    user_msg, assistant_msg, confidence, urgency = await ChatService(
        session, settings
    ).send_message(conversation_id, current_user, payload.content)
    return DataResponse(
        data=SendMessageResponse(
            user_message=MessagePublic.model_validate(user_msg),
            assistant_message=MessagePublic.model_validate(assistant_msg),
            confidence=confidence,
            urgency=urgency,
        )
    )


@router.delete(
    "/{conversation_id}", response_model=MessageResponse, summary="Delete a conversation"
)
async def delete_conversation(
    conversation_id: uuid.UUID,
    current_user: CurrentUser,
    session: DbSession,
    settings: SettingsDep,
) -> MessageResponse:
    await ChatService(session, settings).delete_conversation(conversation_id, current_user)
    return MessageResponse(message="Conversation deleted.")
