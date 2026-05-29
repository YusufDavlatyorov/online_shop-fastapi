from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from account.models import User
from account.views import get_current_user
from chat.models import ChatConversation, ChatMessage, AIChatMessage
from chat.schemas import (
    AIChatIn, AIChatMessageOut, AIChatResponse,
    ChatMessageOut, ConversationOut, ConversationStart, MessageSend,
)
from chat.views import (
    ai_chat, clear_ai_history, get_ai_history,
    get_conversation, get_or_create_conversation,
    list_my_conversations, send_message,
)
from database import get_session

# ─── Seller ↔ Buyer Chat ─────────────────────────────────────────────────────
chat_router = APIRouter(prefix="/chat", tags=["chat: seller-buyer"])


@chat_router.post("/conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
async def start_conversation(
    payload: ConversationStart,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> ChatConversation:
    """Start or get existing conversation with a seller (or buyer, if you are a seller)."""
    return await get_or_create_conversation(session, user, payload)


@chat_router.get("/conversations", response_model=list[ConversationOut])
async def my_conversations(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[ChatConversation]:
    return await list_my_conversations(session, user)


@chat_router.get("/conversations/{conv_id}", response_model=ConversationOut)
async def conversation_detail(
    conv_id: int,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> ChatConversation:
    return await get_conversation(session, conv_id, user)


@chat_router.post("/conversations/{conv_id}/messages", response_model=ChatMessageOut, status_code=status.HTTP_201_CREATED)
async def post_message(
    conv_id: int,
    payload: MessageSend,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> ChatMessage:
    return await send_message(session, conv_id, user, payload)


# ─── AI Chat ─────────────────────────────────────────────────────────────────
ai_router = APIRouter(prefix="/ai/chat", tags=["chat: AI assistant"])


@ai_router.post("", response_model=AIChatResponse)
async def ai_message(
    payload: AIChatIn,
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> AIChatResponse:
    """Send a message to the AI shopping assistant (Groq / LLaMA 3)."""
    reply, history = await ai_chat(session, user, payload.message)
    return AIChatResponse(reply=reply, history=history)


@ai_router.get("/history", response_model=list[AIChatMessageOut])
async def ai_history(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[AIChatMessage]:
    return await get_ai_history(session, user)


@ai_router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def ai_clear_history(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    await clear_ai_history(session, user)
