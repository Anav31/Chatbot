from sentence_transformers import SentenceTransformer

from app.core.config.settings import settings


class EmbeddingService:

    model = SentenceTransformer(
        settings.EMBEDDING_MODEL
    )

    @staticmethod
    def generate_embedding(text: str):

        return EmbeddingService.model.encode(text)