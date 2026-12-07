import faiss
import numpy as np


class FAISSService:

    def __init__(self):

        self.index = None

    def create_index(self, embeddings):

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        if (
            embeddings.ndim != 2
            or embeddings.shape[0] == 0
            or embeddings.shape[1] == 0
        ):
            raise ValueError(
                "Invalid or empty embeddings."
            )

        dimension = embeddings.shape[1]

        index = faiss.IndexFlatL2(dimension)

        index.add(embeddings)

        self.index = index

    def search(
        self,
        query_embedding,
        top_k=3
    ):

        index = self.index

        if (
            index is None
            or index.ntotal == 0
            or top_k <= 0
        ):
            return []

        top_k = min(top_k, index.ntotal)

        query_embedding = np.asarray(
            [query_embedding],
            dtype=np.float32
        )

        distances, indices = index.search(
            query_embedding,
            top_k
        )

        results = []

        for i in range(top_k):

            best_index = int(indices[0][i])

            if best_index < 0:
                continue

            distance = float(distances[0][i])

            results.append({
                "index": best_index,
                "distance": distance
            })

        return results