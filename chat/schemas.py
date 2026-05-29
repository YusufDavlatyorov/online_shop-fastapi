from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationStart(BaseModel):
    seller_id: int = Field(gt=0)
    product_id: int | None = Field(default=None, gt=0)


class MessageSend(BaseModel):
    content: str = Field(min_length=1, max_length=4000)


class SenderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: str


class ChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    conversation_id: int
    sender_id: int
    content: str
    is_read: bool
    created_at: datetime
    sender: SenderOut


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    buyer_id: int
    seller_id: int
    product_id: int | None
    created_at: datetime
    buyer: SenderOut
    seller: SenderOut
    messages: list[ChatMessageOut]


# AI Chat
class AIChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class AIChatMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: str
    content: str
    created_at: datetime


class AIChatResponse(BaseModel):
    reply: str
    history: list[AIChatMessageOut]
