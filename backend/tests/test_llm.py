from unittest.mock import patch, MagicMock


def _make_embedding(values):
    """Create a mock embedding object with a .values attribute."""
    emb = MagicMock()
    emb.values = values
    return emb


@patch("llm.client")
def test_get_embeddings_returns_vectors(mock_client):
    mock_result = MagicMock()
    mock_result.embeddings = [
        _make_embedding([0.1, 0.2, 0.3]),
        _make_embedding([0.4, 0.5, 0.6]),
    ]
    mock_client.models.embed_content.return_value = mock_result

    from llm import get_embeddings

    vectors = get_embeddings(["hello", "world"])

    assert len(vectors) == 2
    assert vectors[0] == [0.1, 0.2, 0.3]
    assert vectors[1] == [0.4, 0.5, 0.6]
    assert all(isinstance(v, list) for v in vectors)
    assert all(isinstance(f, float) for v in vectors for f in v)
    mock_client.models.embed_content.assert_called_once()


@patch("llm.client")
def test_ask_with_context_includes_context(mock_client):
    mock_response = MagicMock()
    mock_response.text = "Table tennis was invented in England."
    mock_client.models.generate_content.return_value = mock_response

    from llm import ask_with_context

    answer = ask_with_context(
        question="Who invented table tennis?",
        context_chunks=["Table tennis originated in England in the 1880s."],
    )

    assert answer == "Table tennis was invented in England."
    call_args = mock_client.models.generate_content.call_args
    prompt = call_args.kwargs["contents"]
    assert "Table tennis originated in England in the 1880s." in prompt
    assert "Who invented table tennis?" in prompt
