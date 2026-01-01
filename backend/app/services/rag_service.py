import logging
from typing import List, Optional, Tuple
from pathlib import Path

from llama_index.core import (
    Document,
    VectorStoreIndex,
    StorageContext,
    Settings as LlamaSettings,
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

from app.config import settings
from app.models.schemas import SourceReference

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG operations using LlamaIndex and ChromaDB"""

    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if RAGService._initialized:
            return

        self.chroma_dir = Path(settings.chroma_dir)
        self.chroma_dir.mkdir(parents=True, exist_ok=True)

        # Initialize embedding model
        logger.info(f"Loading embedding model: {settings.embedding_model}")
        self.embed_model = HuggingFaceEmbedding(
            model_name=settings.embedding_model,
            cache_folder="/root/.cache/huggingface",
        )

        # Configure LlamaIndex settings
        LlamaSettings.embed_model = self.embed_model
        LlamaSettings.chunk_size = settings.chunk_size
        LlamaSettings.chunk_overlap = settings.chunk_overlap

        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path=str(self.chroma_dir))
        self.collection = self.chroma_client.get_or_create_collection(
            name="pdf_documents",
            metadata={"hnsw:space": "cosine"}
        )

        # Initialize vector store
        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
        self.storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )

        # Load or create index
        self._load_or_create_index()

        RAGService._initialized = True
        logger.info("RAG Service initialized successfully")

    def _load_or_create_index(self):
        """Load existing index or create a new one"""
        try:
            if self.collection.count() > 0:
                self.index = VectorStoreIndex.from_vector_store(
                    self.vector_store,
                    embed_model=self.embed_model,
                )
                logger.info(f"Loaded existing index with {self.collection.count()} documents")
            else:
                self.index = VectorStoreIndex.from_documents(
                    [],
                    storage_context=self.storage_context,
                    embed_model=self.embed_model,
                )
                logger.info("Created new empty index")
        except Exception as e:
            logger.error(f"Error loading index: {e}")
            self.index = VectorStoreIndex.from_documents(
                [],
                storage_context=self.storage_context,
                embed_model=self.embed_model,
            )

    def add_documents(self, documents: List[dict]) -> int:
        """
        Add documents to the vector store.
        Returns the number of chunks created.
        """
        if not documents:
            return 0

        # Convert to LlamaIndex documents
        llama_docs = []
        for doc in documents:
            llama_doc = Document(
                text=doc["content"],
                metadata=doc["metadata"],
            )
            llama_docs.append(llama_doc)

        # Parse into nodes
        parser = SentenceSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        nodes = parser.get_nodes_from_documents(llama_docs)

        # Add to index
        self.index.insert_nodes(nodes)

        logger.info(f"Added {len(nodes)} chunks from {len(documents)} document pages")
        return len(nodes)

    def query(
        self,
        query_text: str,
        top_k: int = None
    ) -> Tuple[str, List[SourceReference]]:
        """
        Query the vector store and return context with sources.
        Returns (context_text, source_references)
        """
        if top_k is None:
            top_k = settings.top_k

        if self.collection.count() == 0:
            return "", []

        # Create retriever
        retriever = self.index.as_retriever(similarity_top_k=top_k)

        # Retrieve relevant nodes
        nodes = retriever.retrieve(query_text)

        if not nodes:
            return "", []

        # Build context and sources
        context_parts = []
        sources = []
        seen_sources = set()

        for node in nodes:
            metadata = node.node.metadata
            content = node.node.text

            # Build source reference
            source_key = f"{metadata.get('filename', 'unknown')}_{metadata.get('page_number', 0)}"

            if source_key not in seen_sources:
                source = SourceReference(
                    document_name=metadata.get("filename", "Documento desconhecido"),
                    page_number=metadata.get("page_number"),
                    content_snippet=content[:300] + "..." if len(content) > 300 else content,
                    relevance_score=node.score if node.score else 0.0,
                )
                sources.append(source)
                seen_sources.add(source_key)

            # Add to context
            source_info = f"[Fonte: {metadata.get('filename', 'unknown')}, Página {metadata.get('page_number', '?')}]"
            context_parts.append(f"{source_info}\n{content}")

        context = "\n\n---\n\n".join(context_parts)
        return context, sources

    def delete_document(self, filename: str) -> bool:
        """Delete all chunks from a specific document"""
        try:
            # Get all IDs for this document
            results = self.collection.get(
                where={"filename": filename}
            )

            if results and results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"Deleted {len(results['ids'])} chunks for {filename}")

                # Reload index
                self._load_or_create_index()
                return True

            return False
        except Exception as e:
            logger.error(f"Error deleting document {filename}: {e}")
            return False

    def get_document_count(self) -> int:
        """Get total number of chunks in the vector store"""
        return self.collection.count()

    def clear_all(self) -> bool:
        """Clear all documents from the vector store"""
        try:
            self.chroma_client.delete_collection("pdf_documents")
            self.collection = self.chroma_client.get_or_create_collection(
                name="pdf_documents",
                metadata={"hnsw:space": "cosine"}
            )
            self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
            self._load_or_create_index()
            logger.info("Cleared all documents from vector store")
            return True
        except Exception as e:
            logger.error(f"Error clearing vector store: {e}")
            return False
