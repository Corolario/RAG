import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import documents_router, chat_router, conversations_router
from app.services.rag_service import RAGService
from app.models.schemas import HealthResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown"""
    # Startup
    logger.info("Starting PDF Chat RAG Application...")

    # Initialize database
    logger.info("Initializing database...")
    init_db()

    # Initialize RAG service (loads embedding model)
    logger.info("Initializing RAG service...")
    RAGService()

    logger.info("Application started successfully!")
    yield

    # Shutdown
    logger.info("Shutting down application...")


app = FastAPI(
    title="PDF Chat RAG",
    description="API para chat com documentos PDF usando RAG",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(conversations_router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint"""
    return {
        "message": "PDF Chat RAG API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    """Health check endpoint"""
    try:
        rag_service = RAGService()
        doc_count = rag_service.get_document_count()
        vector_status = "healthy"
    except Exception as e:
        logger.error(f"Vector store health check failed: {e}")
        doc_count = 0
        vector_status = "unhealthy"

    try:
        from app.database import SessionLocal
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"

    overall_status = "healthy" if db_status == "healthy" and vector_status == "healthy" else "unhealthy"

    return HealthResponse(
        status=overall_status,
        database=db_status,
        vector_store=vector_status,
        documents_count=doc_count,
    )
