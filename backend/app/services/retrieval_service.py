import numpy as np
from app.core.config.settings import settings
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import logging

logger = logging.getLogger(__name__)

class RetrievalService:

    def __init__(self, documents):

        self.documents = []

        self.texts = []

        for doc in documents:

            answer = doc.get("answer", "")

            question_variants = " ".join(
                doc.get("question_variants", [])
            )

            tags = " ".join(
                doc.get("tags", [])
            )

            intent = doc.get("intent", "")

            combined_text = f"""
            Intent: {intent}
            Questions: {question_variants}
            Tags: {tags}
            Answer: {answer}
            """

            if answer and isinstance(answer, str):

                self.documents.append(doc)

                self.texts.append(combined_text)

        logger.info(
            "Valid knowledge base documents: %d",
            len(self.documents)
        )

        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL
        )

        # GENERATE EMBEDDINGS
        if self.texts:

            self.embeddings = self.model.encode(
                self.texts,
                convert_to_numpy=True
            )

        else:

            self.embeddings = np.array([])

    def search(self, query, top_k=5):

        """
        Optimized semantic retrieval.
        """

        # SAFETY CHECK
        if len(self.embeddings) == 0:

            logger.warning("No embeddings available.")

            return []

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True
        )

        similarities = cosine_similarity(
            query_embedding,
            self.embeddings
        )[0]

        top_indices = np.argsort(
            similarities
        )[::-1][:top_k]

        results = []

        used_answers = set()

        for idx in top_indices:

            doc = self.documents[idx]

            score = float(similarities[idx])

            answer = doc["answer"]

            # DUPLICATE FILTER
            if answer in used_answers:
                continue

            used_answers.add(answer)

            results.append({
                "score": score,
                "document": doc
            })

        return results