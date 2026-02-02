import importlib
from unittest.mock import patch, MagicMock

import chromadb
import pytest


def _fake_embeddings(texts):
    """Generate deterministic fake embeddings based on text content.

    Different texts get different vectors so cosine similarity works realistically.
    """
    vectors = []
    for text in texts:
        # Use hash of text to create a deterministic 768-dim vector
        h = hash(text) % (10**9)
        base = [(h >> i & 1) * 0.1 + i * 0.001 for i in range(768)]
        vectors.append(base)
    return vectors


@pytest.fixture(autouse=True)
def _isolated_vector_store(tmp_path, monkeypatch):
    """Provide each test with a fresh ChromaDB + reimported vector_store module."""
    # Patch BEFORE importing vector_store so it picks up our temp path
    monkeypatch.setattr("llm.get_embeddings", _fake_embeddings)

    # Create a fresh chroma client pointed at tmp dir
    tmp_client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    tmp_collection = tmp_client.get_or_create_collection(
        name="rag_chunks",
        metadata={"hnsw:space": "cosine"},
    )

    # Import (or reimport) vector_store and swap its internals
    import vector_store

    importlib.reload(vector_store)
    vector_store._client = tmp_client
    vector_store._collection = tmp_collection
    # Also patch get_embeddings inside the reloaded module
    monkeypatch.setattr(vector_store, "get_embeddings", _fake_embeddings)

    return vector_store


def test_store_and_query(_isolated_vector_store):
    vs = _isolated_vector_store

    chunks = [
        "Table tennis originated in England in the 1880s.",
        "The game is played on a hard table divided by a net.",
        "Players use small rackets to hit a lightweight ball.",
    ]
    stored = vs.store_chunks(chunks, "https://example.com/tt", "Table Tennis")
    assert stored == 3

    results = vs.query_chunks("Where did table tennis originate?", n_results=2)
    assert len(results) > 0
    assert all(isinstance(r, str) for r in results)


def test_upsert_overwrites(_isolated_vector_store):
    vs = _isolated_vector_store

    url = "https://example.com/page"
    vs.store_chunks(["chunk A", "chunk B"], url, "Page")
    vs.store_chunks(["chunk C"], url, "Page Updated")

    # After re-scraping with 1 chunk, should only have 1 chunk, not 3
    count = vs._collection.count()
    assert count == 1

    sources = vs.list_sources()
    assert len(sources) == 1
    assert sources[0]["title"] == "Page Updated"


def test_list_sources(_isolated_vector_store):
    vs = _isolated_vector_store

    vs.store_chunks(["chunk 1"], "https://a.com", "Site A")
    vs.store_chunks(["chunk 2"], "https://b.com", "Site B")

    sources = vs.list_sources()
    urls = {s["url"] for s in sources}
    assert urls == {"https://a.com", "https://b.com"}
    assert len(sources) == 2


def test_query_empty_db(_isolated_vector_store):
    vs = _isolated_vector_store

    results = vs.query_chunks("anything")
    assert results == []
