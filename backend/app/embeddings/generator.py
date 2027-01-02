
from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-base-en-v1.5"


class EmbeddingGenerator:
    def __init__(self, model_name: str = MODEL_NAME):
        # Load the embedding model once for reuse.
        self.model = SentenceTransformer(model_name)

    def generate(self, texts: list[str]) -> list[list[float]]:
        # Convert input texts into normalized embedding vectors.
        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        # Return embeddings as standard Python lists.
        return embeddings.tolist()
