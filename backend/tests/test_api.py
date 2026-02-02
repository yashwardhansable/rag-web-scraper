from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_scrape_invalid_url():
    response = client.post("/scrape", json={"url": "not-a-url"})
    assert response.status_code == 422


@patch("main.store_chunks", return_value=5)
@patch("main.chunk_text", return_value=["chunk1", "chunk2", "chunk3", "chunk4", "chunk5"])
@patch("main.scrape_url", return_value={"title": "Test Page", "text": "Some long text content", "url": "https://example.com"})
def test_scrape_success(mock_scrape, mock_chunk, mock_store):
    response = client.post("/scrape", json={"url": "https://example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["chunks"] == 5
    assert data["title"] == "Test Page"
    mock_scrape.assert_called_once_with("https://example.com/")
    mock_chunk.assert_called_once()
    mock_store.assert_called_once()


@patch("main.query_chunks", return_value=[])
def test_chat_no_content(mock_query):
    response = client.post("/chat", json={"question": "What is this?"})
    assert response.status_code == 200
    data = response.json()
    assert "No content" in data["answer"] or "scrape" in data["answer"].lower()


@patch("main.ask_with_context", return_value="Table tennis is a sport.")
@patch("main.query_chunks", return_value=["chunk about table tennis"])
def test_chat_with_content(mock_query, mock_ask):
    response = client.post("/chat", json={"question": "What is table tennis?"})
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Table tennis is a sport."
    mock_query.assert_called_once_with("What is table tennis?")
    mock_ask.assert_called_once_with("What is table tennis?", ["chunk about table tennis"])


@patch("main.list_sources", return_value=[])
def test_sources_empty(mock_list):
    response = client.get("/sources")
    assert response.status_code == 200
    assert response.json() == []
