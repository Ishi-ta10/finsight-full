from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class ChatRequest(BaseModel):
    user_id: int
    session_id: Optional[UUID] = None
    message: str


class ChatResponse(BaseModel):
    session_id: UUID
    reply: str
    tools_used: list[str] = []


class FlaggedTransaction(BaseModel):
    transaction_id: UUID
    amount: float
    merchant_name: Optional[str] = None
    category: Optional[str] = None
    anomaly_score: float
    reason: str


class AnomalyScanResponse(BaseModel):
    user_id: int
    newly_flagged_count: int
    flagged: list[FlaggedTransaction]


class ChatMessageOut(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: Optional[str] = None
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    session_id: UUID
    messages: list[ChatMessageOut]
