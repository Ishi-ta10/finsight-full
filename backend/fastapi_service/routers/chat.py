from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from agent import tools as agent_tools
from agent.graph import run_agent
from database import get_db
from models.schemas import (
    ChatHistoryResponse,
    ChatMessageOut,
    ChatRequest,
    ChatResponse,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/message", response_model=ChatResponse)
def post_message(payload: ChatRequest, db: Session = Depends(get_db)):
    user_id = payload.user_id

    # 1. Resolve or create the chat session.
    session_id = payload.session_id
    if session_id is None:
        session_id = uuid4()
        _create_session(db, session_id, user_id)
    else:
        exists = db.execute(
            text("SELECT 1 FROM chat_sessions WHERE id = CAST(:sid AS uuid)"),
            {"sid": str(session_id)},
        ).first()
        if exists is None:
            _create_session(db, session_id, user_id)

    # 2. Persist the incoming user message.
    _insert_message(db, session_id, "user", payload.message)

    # 3. Run the agent with the trusted user_id bound via context var.
    token = agent_tools.current_user_id.set(user_id)
    try:
        reply, tools_used = run_agent(payload.message, user_id)
    finally:
        agent_tools.current_user_id.reset(token)

    # 4. Persist the assistant reply.
    _insert_message(db, session_id, "assistant", reply)

    return ChatResponse(session_id=session_id, reply=reply, tools_used=tools_used)


@router.get("/sessions/{session_id}/messages", response_model=ChatHistoryResponse)
def get_session_messages(
    session_id: UUID,
    user_id: int = Query(..., description="Owner user id (auth_user.id)."),
    db: Session = Depends(get_db),
):
    """Return the full message history for a chat session (oldest first).

    The session must belong to the given user_id, otherwise 404 is returned.
    """
    owner = db.execute(
        text(
            "SELECT 1 FROM chat_sessions "
            "WHERE id = CAST(:sid AS uuid) AND user_id = :uid"
        ),
        {"sid": str(session_id), "uid": user_id},
    ).first()
    if owner is None:
        raise HTTPException(status_code=404, detail="Chat session not found for this user.")

    rows = db.execute(
        text(
            """
            SELECT id, session_id, role, content, created_at
            FROM chat_messages
            WHERE session_id = CAST(:sid AS uuid)
            ORDER BY created_at ASC
            """
        ),
        {"sid": str(session_id)},
    ).mappings().all()

    messages = [ChatMessageOut(**dict(r)) for r in rows]
    return ChatHistoryResponse(session_id=session_id, messages=messages)


def _create_session(db: Session, session_id, user_id: int) -> None:
    db.execute(
        text(
            "INSERT INTO chat_sessions (id, user_id) "
            "VALUES (CAST(:sid AS uuid), :uid)"
        ),
        {"sid": str(session_id), "uid": user_id},
    )
    db.commit()


def _insert_message(db: Session, session_id, role: str, content: str) -> None:
    db.execute(
        text(
            """
            INSERT INTO chat_messages (id, session_id, role, content)
            VALUES (CAST(:mid AS uuid), CAST(:sid AS uuid), :role, :content)
            """
        ),
        {
            "mid": str(uuid4()),
            "sid": str(session_id),
            "role": role,
            "content": content,
        },
    )
    db.commit()
