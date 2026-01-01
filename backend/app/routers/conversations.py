import logging
from typing import List

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import get_db, Conversation, Message
from app.models.schemas import (
    ConversationResponse,
    ConversationDetailResponse,
    ConversationCreate,
    ChatMessage,
    MessageRole,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[ConversationResponse])
async def list_conversations(db: Session = Depends(get_db)):
    """List all conversations"""
    conversations = db.query(Conversation).order_by(
        Conversation.updated_at.desc()
    ).all()

    result = []
    for conv in conversations:
        result.append(ConversationResponse(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=conv.message_count,
        ))

    return result


@router.post("", response_model=ConversationResponse)
async def create_conversation(
    data: ConversationCreate,
    db: Session = Depends(get_db),
):
    """Create a new conversation"""
    conversation = Conversation(
        title=data.title or "Nova conversa"
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0,
    )


@router.get("/{conversation_id}", response_model=ConversationDetailResponse)
async def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    """Get a conversation with all messages"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")

    # Get messages
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at).all()

    chat_messages = []
    for msg in messages:
        chat_messages.append(ChatMessage(
            role=MessageRole(msg.role),
            content=msg.content,
            sources=msg.sources,
            created_at=msg.created_at,
        ))

    return ConversationDetailResponse(
        id=conversation.id,
        title=conversation.title,
        messages=chat_messages,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


@router.put("/{conversation_id}/title")
async def update_conversation_title(
    conversation_id: int,
    data: ConversationCreate,
    db: Session = Depends(get_db),
):
    """Update conversation title"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")

    conversation.title = data.title or conversation.title
    db.commit()

    return {"message": "Título atualizado com sucesso"}


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    """Delete a conversation and all its messages"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")

    db.delete(conversation)
    db.commit()

    return {"message": "Conversa excluída com sucesso"}


@router.delete("")
async def delete_all_conversations(db: Session = Depends(get_db)):
    """Delete all conversations"""
    db.query(Message).delete()
    db.query(Conversation).delete()
    db.commit()

    return {"message": "Todas as conversas foram excluídas"}
