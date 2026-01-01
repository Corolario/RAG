import os
import logging
from typing import List, Tuple
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

from app.config import settings

logger = logging.getLogger(__name__)


class PDFService:
    """Service for processing PDF files with text and table extraction"""

    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, filename: str, content: bytes) -> str:
        """Save uploaded file and return the path"""
        # Sanitize filename
        safe_filename = self._sanitize_filename(filename)
        file_path = self.upload_dir / safe_filename

        # Handle duplicate filenames
        counter = 1
        original_stem = file_path.stem
        while file_path.exists():
            file_path = self.upload_dir / f"{original_stem}_{counter}{file_path.suffix}"
            counter += 1

        with open(file_path, "wb") as f:
            f.write(content)

        return str(file_path)

    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to prevent path traversal"""
        # Remove path components
        filename = os.path.basename(filename)
        # Replace problematic characters
        for char in ['/', '\\', '..', '\x00']:
            filename = filename.replace(char, '_')
        return filename

    def extract_text_and_tables(self, file_path: str) -> Tuple[List[dict], int]:
        """
        Extract text and tables from PDF.
        Returns list of page contents and total page count.
        """
        pages_content = []

        try:
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)

                for page_num, page in enumerate(pdf.pages, 1):
                    page_data = {
                        "page_number": page_num,
                        "text": "",
                        "tables": []
                    }

                    # Extract text
                    text = page.extract_text() or ""
                    page_data["text"] = text.strip()

                    # Extract tables
                    tables = page.extract_tables()
                    for table in tables:
                        if table:
                            # Convert table to formatted string
                            table_str = self._format_table(table)
                            page_data["tables"].append(table_str)

                    pages_content.append(page_data)

            return pages_content, page_count

        except Exception as e:
            logger.error(f"Error extracting content from {file_path}: {e}")
            raise

    def _format_table(self, table: List[List]) -> str:
        """Format table data as readable text"""
        if not table:
            return ""

        formatted_rows = []
        for row in table:
            # Clean and join cells
            cells = [str(cell).strip() if cell else "" for cell in row]
            formatted_rows.append(" | ".join(cells))

        return "\n".join(formatted_rows)

    def prepare_documents_for_indexing(
        self,
        file_path: str,
        filename: str
    ) -> List[dict]:
        """
        Prepare PDF content as documents for LlamaIndex indexing.
        Returns list of document dicts with metadata.
        """
        pages_content, page_count = self.extract_text_and_tables(file_path)
        documents = []

        for page in pages_content:
            # Combine text and tables
            content_parts = []

            if page["text"]:
                content_parts.append(page["text"])

            if page["tables"]:
                content_parts.append("\n\n--- Tabelas ---\n")
                for i, table in enumerate(page["tables"], 1):
                    content_parts.append(f"\nTabela {i}:\n{table}")

            full_content = "\n".join(content_parts)

            if full_content.strip():
                documents.append({
                    "content": full_content,
                    "metadata": {
                        "filename": filename,
                        "file_path": file_path,
                        "page_number": page["page_number"],
                        "has_tables": len(page["tables"]) > 0,
                    }
                })

        return documents

    def get_page_count(self, file_path: str) -> int:
        """Get total page count of a PDF"""
        try:
            reader = PdfReader(file_path)
            return len(reader.pages)
        except Exception as e:
            logger.error(f"Error getting page count for {file_path}: {e}")
            return 0

    def delete_file(self, file_path: str) -> bool:
        """Delete a PDF file"""
        try:
            path = Path(file_path)
            if path.exists() and path.is_file():
                path.unlink()
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
            return False
