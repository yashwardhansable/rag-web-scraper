import hashlib

import chromadb

from llm import get_embeddings

CHROMA_PATH = "../chroma_data"

_client = chromadb.PersistentClient(path=CHROMA_PATH)
_collection = _client.get_or_create_collection(
    name="rag_chunks",
    metadata={"hnsw:space": "cosine"},
)


def _url_hash(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()[:16]


def store_chunks(chunks: list[str], url: str, title: str) -> int:
    """Embed chunks and upsert into ChromaDB. Returns number of chunks stored."""
    if not chunks:
        return 0

    embeddings = get_embeddings(chunks)
    url_h = _url_hash(url)
    ids = [f"{url_h}_{i}" for i in range(len(chunks))]
    metadatas = [{"url": url, "title": title, "chunk_index": i} for i in range(len(chunks))]

    # Delete any existing chunks for this URL before upserting
    # to handle the case where re-scrape produces fewer chunks
    existing = _collection.get(where={"url": url})
    if existing["ids"]:
        _collection.delete(ids=existing["ids"])

    _collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)


def query_chunks(question: str, n_results: int = 5) -> list[str]:
    """Embed question, query ChromaDB, return top matching chunk texts."""
    count = _collection.count()
    if count == 0:
        return []

    embedding = get_embeddings([question])[0]
    results = _collection.query(
        query_embeddings=[embedding],
        n_results=min(n_results, count),
    )
    return results["documents"][0] if results["documents"] else []


def list_sources() -> list[dict]:
    """Return distinct scraped URLs with their titles."""
    all_meta = _collection.get()["metadatas"]
    if not all_meta:
        return []

    seen = {}
    for meta in all_meta:
        url = meta["url"]
        if url not in seen:
            seen[url] = {"url": url, "title": meta.get("title", "")}
    return list(seen.values())
