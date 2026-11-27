"""Chunking Service - Fixed-size overlapping chunking using LangChain RecursiveCharacterTextSplitter for clinical guidelines."""

from typing import List, Dict, Any, Optional
import logging
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)


class ChunkingService:
    """Service for fixed-size overlapping chunking of clinical guideline documents using LangChain."""

    def __init__(
        self,
        chunk_size: int = 2000,
        chunk_overlap: int = 200,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_clinical_document(
        self,
        text: str,
        category: str,
        guideline_version: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Chunk clinical guideline document with fixed-size overlapping chunks using LangChain.

        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text or len(text.strip()) == 0:
            logger.warning("Empty text provided for chunking")
            return []

        text = self._clean_text(text)
        chunks = self.text_splitter.create_documents([text])

        formatted_chunks = []
        current_pos = 0

        for idx, chunk in enumerate(chunks):
            chunk_text = chunk.page_content
            chunk_length = len(chunk_text)

            chunk_start = text.find(chunk_text, current_pos)
            if chunk_start == -1:
                chunk_start = current_pos
            chunk_end = chunk_start + chunk_length
            current_pos = chunk_start + (chunk_length - self.chunk_overlap)

            formatted_chunks.append({
                "chunk_text": chunk_text,
                "chunk_index": idx,
                "char_start": chunk_start,
                "char_end": chunk_end,
                "token_estimate": self._estimate_tokens(chunk_text),
                "metadata": {
                    "category": category,
                    "guideline_version": guideline_version,
                }
            })

        logger.info(
            f"Chunked clinical document into {len(formatted_chunks)} chunks "
            f"(chunk_size={self.chunk_size} chars, overlap={self.chunk_overlap} chars)"
        )
        return formatted_chunks

    def _clean_text(self, text: str) -> str:
        """Clean and normalize document text."""
        import re
        text = re.sub(r' +', ' ', text)
        return text

    def _estimate_tokens(self, text: str) -> int:
        """Rough estimation of token count (~4 characters per token)."""
        return len(text) // 4
