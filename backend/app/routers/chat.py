import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import get_db, Conversation, Message
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import RAGService
from app.services.llm_service import LLMService

router = APIRouter(prefix="/chat", tags=["chat"])
logger = logging.getLogger(__name__)


def get_rag_service() -> RAGService:
    return RAGService()


def get_llm_service() -> LLMService:
    return LLMService()


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    rag_service: RAGService = Depends(get_rag_service),
    llm_service: LLMService = Depends(get_llm_service),
):
    """Send a message and get a response based on the uploaded documents"""

    # Check if there are any documents
    if rag_service.get_document_count() == 0:
        raise HTTPException(
            status_code=400,
            detail="Nenhum documento foi carregado. Por favor, faça o upload de documentos primeiro."
        )

    # Get or create conversation
    if request.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == request.conversation_id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversa não encontrada")
    else:
        # Create new conversation with first message as title
        title = request.message[:50] + "..." if len(request.message) > 50 else request.message
        conversation = Conversation(title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Get conversation history
    history = []
    if request.conversation_id:
        messages = db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).order_by(Message.created_at).all()

        for msg in messages:
            history.append({
                "role": msg.role,
                "content": msg.content
            })

    # Query RAG for relevant context
    context, sources = rag_service.query(request.message)

    if not context:
        # No relevant documents found
        response_text = "Não encontrei informações relevantes nos documentos carregados para responder sua pergunta."
        model_used = "none"
    else:
        # Prepare messages for LLM
        chat_messages = llm_service.prepare_chat_messages(
            user_message=request.message,
            history=history
        )

        # Get response from LLM with fallback
        try:
            response_text, model_used = await llm_service.chat_with_fallback(
                messages=chat_messages,
                context=context
            )
        except Exception as e:
            logger.error(f"LLM error: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao processar a mensagem: {str(e)}"
            )

    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )
    db.add(user_message)

    # Save assistant message with sources
    sources_data = [s.model_dump() for s in sources] if sources else None
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=response_text,
        sources=sources_data,
        model_used=model_used,
    )
    db.add(assistant_message)
    db.commit()

    return ChatResponse(
        message=response_text,
        sources=sources,
        conversation_id=conversation.id,
        model_used=model_used,
    )
