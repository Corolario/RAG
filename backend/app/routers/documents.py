import logging
from typing import List
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db, Document
from app.models.schemas import DocumentResponse, DocumentListResponse
from app.services.pdf_service import PDFService
from app.services.rag_service import RAGService
from app.config import settings

router = APIRouter(prefix="/documents", tags=["documents"])
logger = logging.getLogger(__name__)

pdf_service = PDFService()


def get_rag_service() -> RAGService:
    return RAGService()


async def process_document(
    document_id: int,
    file_path: str,
    filename: str,
    db: Session
):
    """Background task to process a document"""
    try:
        # Update status to processing
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return

        doc.status = "processing"
        db.commit()

        # Extract content from PDF
        documents = pdf_service.prepare_documents_for_indexing(file_path, filename)
        page_count = pdf_service.get_page_count(file_path)

        # Add to RAG index
        rag_service = RAGService()
        chunk_count = rag_service.add_documents(documents)

        # Update document record
        doc.status = "completed"
        doc.page_count = page_count
        doc.chunk_count = chunk_count
        doc.processed_at = datetime.utcnow()
        db.commit()

        logger.info(f"Successfully processed document: {filename}")

    except Exception as e:
        logger.error(f"Error processing document {filename}: {e}")
        doc = db.query(Document).filter(Document.id == document_id).first()
        if doc:
            doc.status = "error"
            doc.error_message = str(e)
            db.commit()


@router.post("/upload", response_model=List[DocumentResponse])
async def upload_documents(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """Upload one or more PDF documents"""
    if not files:
        raise HTTPException(status_code=400, detail="Nenhum arquivo enviado")

    uploaded_docs = []

    for file in files:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"Arquivo {file.filename} não é um PDF válido"
            )

        # Check file size
        content = await file.read()
        if len(content) > settings.max_upload_size:
            raise HTTPException(
                status_code=400,
                detail=f"Arquivo {file.filename} excede o tamanho máximo de 100MB"
            )

        # Save file
        file_path = await pdf_service.save_upload(file.filename, content)

        # Create database record
        doc = Document(
            filename=file.filename,
            file_path=file_path,
            status="pending",
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)

        # Schedule background processing
        background_tasks.add_task(
            process_document,
            doc.id,
            file_path,
            file.filename,
            db
        )

        uploaded_docs.append(doc)

    return uploaded_docs


@router.get("", response_model=DocumentListResponse)
async def list_documents(db: Session = Depends(get_db)):
    """List all uploaded documents"""
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    return DocumentListResponse(documents=documents, total=len(documents))


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, db: Session = Depends(get_db)):
    """Get a specific document by ID"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    return doc


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    rag_service: RAGService = Depends(get_rag_service),
):
    """Delete a document and its chunks"""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")

    # Delete from vector store
    rag_service.delete_document(doc.filename)

    # Delete file
    pdf_service.delete_file(doc.file_path)

    # Delete from database
    db.delete(doc)
    db.commit()

    return {"message": "Documento excluído com sucesso"}


@router.delete("")
async def delete_all_documents(
    db: Session = Depends(get_db),
    rag_service: RAGService = Depends(get_rag_service),
):
    """Delete all documents"""
    # Clear vector store
    rag_service.clear_all()

    # Delete all files
    documents = db.query(Document).all()
    for doc in documents:
        pdf_service.delete_file(doc.file_path)

    # Delete from database
    db.query(Document).delete()
    db.commit()

    return {"message": "Todos os documentos foram excluídos"}
