
import numpy as np

from app.embeddings import generator


class MockModel:
    """Return predictable NumPy embeddings for testing."""

    def encode(self, texts, **kwargs):
        return np.array([[0.1, 0.2, 0.3] for _ in texts])


def test_generate_returns_empty_list(monkeypatch):
    monkeypatch.setattr(generator, "SentenceTransformer", lambda _: MockModel())

    embedding_generator = generator.EmbeddingGenerator()

    assert embedding_generator.generate([]) == []


def test_generate_returns_embeddings_as_lists(monkeypatch):
    monkeypatch.setattr(generator, "SentenceTransformer", lambda _: MockModel())

    embedding_generator = generator.EmbeddingGenerator()
    embeddings = embedding_generator.generate(["Hello", "World"])

    assert len(embeddings) == 2
    assert embeddings[0] == [0.1, 0.2, 0.3]
    assert embeddings[1] == [0.1, 0.2, 0.3]


def test_generate_returns_correct_number_of_embeddings(monkeypatch):
    monkeypatch.setattr(generator, "SentenceTransformer", lambda _: MockModel())

    embedding_generator = generator.EmbeddingGenerator()
    embeddings = embedding_generator.generate(
        ["FastAPI", "RAG", "Embeddings"]
    )

    assert len(embeddings) == 3
