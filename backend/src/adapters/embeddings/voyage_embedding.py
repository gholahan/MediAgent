"""Voyage AI Embedding Adapter - Implementation using voyage-3 model."""

import logging
from typing import List, Optional
import voyageai

from src.application.ports.outbound.embedding_service import EmbeddingService
from src.config.settings import settings

logger = logging.getLogger(__name__)


class VoyageAIEmbeddingAdapter(EmbeddingService):
    """Adapter for Voyage AI embeddings using voyage-3 model (1024 dimensions)."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.VOYAGE_API_KEY
        self.client = voyageai.Client(api_key=self.api_key)
        self.model = "voyage-3"
        self.embedding_dim = 1024

    def get_embedding_dimension(self) -> int:
        return self.embedding_dim

    def get_model_name(self) -> str:
        return self.model

    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            result = self.client.embed(
                texts=[text],
                model=self.model,
                input_type="document"
            )
            return result.embeddings[0]
        except Exception as e:
            logger.error(f"Error generating Voyage AI embedding: {e}")
            raise

    async def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 128
    ) -> List[List[float]]:
        """Generate embeddings for multiple texts in batches."""
        if not texts:
            return []

        all_embeddings = []

        try:
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                logger.info(f"Embedding batch {i // batch_size + 1}: {len(batch)} texts")

                result = self.client.embed(
                    texts=batch,
                    model=self.model,
                    input_type="document"
                )
                all_embeddings.extend(result.embeddings)

            return all_embeddings
        except Exception as e:
            logger.error(f"Error batch embedding with Voyage AI: {e}")
            raise

    async def embed_query(self, query: str) -> List[float]:
        """Generate embedding for a search query."""
        try:
            result = self.client.embed(
                texts=[query],
                model=self.model,
                input_type="query"
            )
            return result.embeddings[0]
        except Exception as e:
            logger.error(f"Error generating query embedding: {e}")
            raise
