import os
import httpx
from fastapi import HTTPException, status
from sqlalchemy import select, or_, and_
from sqlalchemy.orm import Session

from account.models import User, UserRole
from chat.models import ChatConversation, ChatMessage, AIChatMessage
from chat.schemas import ConversationStart, MessageSend
from notifications.views import create_notification
from products.models import Product

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama3-8b-8192"

AI_SYSTEM_PROMPT = (
    "You are a helpful shopping assistant for an online marketplace. "
    "You help buyers find products, understand orders, answer questions about the shop, "
    "and provide general shopping advice. Be friendly, concise, and helpful. "
    "If asked about specific orders or products, let the user know you don't have "
    "real-time access to their account data but can answer general questions."
)


# ─── Seller-Buyer Chat ────────────────────────────────────────────────────────

async def get_or_create_conversation(
    session: Session, user: User, payload: ConversationStart
) -> ChatConversation:
    """Buyer starts or retrieves conversation with seller."""
    if user.role == UserRole.seller and user.id == payload.seller_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot chat with yourself",
        )

    # Determine buyer/seller
    if user.role == UserRole.buyer:
        buyer_id = user.id
        seller_id = payload.seller_id
    else:
        # seller initiating — they are the seller; seller_id in payload is buyer
        buyer_id = payload.seller_id
        seller_id = user.id

    # Check seller exists and has seller role
    seller_result = session.execute(
        select(User).where(User.id == seller_id, User.role == UserRole.seller)
    )
    if seller_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Seller not found"
        )

    # Find existing conversation
    q = select(ChatConversation).where(
        ChatConversation.buyer_id == buyer_id,
        ChatConversation.seller_id == seller_id,
    )
    if payload.product_id is not None:
        q = q.where(ChatConversation.product_id == payload.product_id)

    result = session.execute(q)
    conv = result.scalar_one_or_none()

    if conv is None:
        conv = ChatConversation(
            buyer_id=buyer_id,
            seller_id=seller_id,
            product_id=payload.product_id,
        )
        session.add(conv)
        session.commit()
        session.refresh(conv)

    return conv


async def list_my_conversations(
    session: Session, user: User
) -> list[ChatConversation]:
    result = session.execute(
        select(ChatConversation).where(
            or_(
                ChatConversation.buyer_id == user.id,
                ChatConversation.seller_id == user.id,
            )
        ).order_by(ChatConversation.id.desc())
    )
    return list(result.scalars().all())


async def get_conversation(
    session: Session, conv_id: int, user: User
) -> ChatConversation:
    result = session.execute(
        select(ChatConversation).where(ChatConversation.id == conv_id)
    )
    conv = result.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if user.id not in (conv.buyer_id, conv.seller_id):
        raise HTTPException(status_code=403, detail="Access denied")

    # Mark incoming messages as read
    for msg in conv.messages:
        if msg.sender_id != user.id and not msg.is_read:
            msg.is_read = True
    session.commit()
    session.refresh(conv)
    return conv


async def send_message(
    session: Session, conv_id: int, user: User, payload: MessageSend
) -> ChatMessage:
    conv = await get_conversation(session, conv_id, user)
    msg = ChatMessage(
        conversation_id=conv.id,
        sender_id=user.id,
        content=payload.content,
    )
    session.add(msg)
    session.commit()
    session.refresh(msg)
    recipient_id = conv.seller_id if user.id == conv.buyer_id else conv.buyer_id
    await create_notification(session, recipient_id, f"New chat message in conversation #{conv.id}")
    return msg


# ─── AI Chat ─────────────────────────────────────────────────────────────────

async def ai_chat(
    session: Session, user: User, user_message: str
) -> tuple[str, list[AIChatMessage]]:
    """Send message to Groq and persist history."""
    search_text = f"%{user_message.strip()}%"
    product_matches = list(
        session.execute(
            select(Product)
            .where(
                or_(
                    Product.name.ilike(search_text),
                    Product.description.ilike(search_text),
                    Product.tags.ilike(search_text),
                    Product.category.ilike(search_text),
                ),
                Product.is_active.is_(True),
            )
            .order_by(Product.average_rating.desc(), Product.total_sold.desc())
            .limit(5)
        ).scalars().all()
    )
    product_context = "\n".join(
        f"- #{product.id}: {product.name}, {product.category}, price {product.price}, rating {product.average_rating}"
        for product in product_matches
    )
    if not GROQ_API_KEY:
        reply_text = (
            "AI provider is not configured, so I searched the catalog locally. "
            + (f"Relevant products:\n{product_context}" if product_context else "No matching products found.")
        )
        user_msg_obj = AIChatMessage(user_id=user.id, role="user", content=user_message)
        ai_msg_obj = AIChatMessage(user_id=user.id, role="assistant", content=reply_text)
        session.add_all([user_msg_obj, ai_msg_obj])
        session.commit()
        result = session.execute(
            select(AIChatMessage).where(AIChatMessage.user_id == user.id).order_by(AIChatMessage.id.asc())
        )
        return reply_text, list(result.scalars().all())

    # Load last 20 messages for context
    result = session.execute(
        select(AIChatMessage)
        .where(AIChatMessage.user_id == user.id)
        .order_by(AIChatMessage.id.desc())
        .limit(20)
    )
    history = list(reversed(result.scalars().all()))

    # Build messages for Groq
    groq_messages = [{"role": "system", "content": f"{AI_SYSTEM_PROMPT}\nCatalog context:\n{product_context or 'No direct matches.'}"}]
    for h in history:
        groq_messages.append({"role": h.role, "content": h.content})
    groq_messages.append({"role": "user", "content": user_message})

    # Call Groq API
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            resp = await client.post(
                GROQ_API_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": groq_messages,
                    "max_tokens": 1024,
                    "temperature": 0.7,
                },
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"AI service error: {e.response.text}",
            )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"AI service unreachable: {str(e)}",
            )

    reply_text = resp.json()["choices"][0]["message"]["content"]

    # Save user message and reply
    user_msg_obj = AIChatMessage(user_id=user.id, role="user", content=user_message)
    ai_msg_obj = AIChatMessage(user_id=user.id, role="assistant", content=reply_text)
    session.add(user_msg_obj)
    session.add(ai_msg_obj)
    session.commit()

    # Return updated history
    result2 = session.execute(
        select(AIChatMessage)
        .where(AIChatMessage.user_id == user.id)
        .order_by(AIChatMessage.id.asc())
    )
    all_history = list(result2.scalars().all())
    return reply_text, all_history


async def get_ai_history(session: Session, user: User) -> list[AIChatMessage]:
    result = session.execute(
        select(AIChatMessage)
        .where(AIChatMessage.user_id == user.id)
        .order_by(AIChatMessage.id.asc())
    )
    return list(result.scalars().all())


async def clear_ai_history(session: Session, user: User) -> None:
    result = session.execute(
        select(AIChatMessage).where(AIChatMessage.user_id == user.id)
    )
    for msg in result.scalars().all():
        session.delete(msg)
    session.commit()
