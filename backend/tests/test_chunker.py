import math
from chunker import chunk_text


def test_empty_text():
    assert chunk_text("") == []
    assert chunk_text(None) == []


def test_short_text():
    text = "Hello, this is a short text."
    chunks = chunk_text(text, chunk_size=800, overlap=200)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_overlap_works():
    # Use a deterministic string long enough to produce multiple chunks
    text = "A" * 1000
    chunks = chunk_text(text, chunk_size=800, overlap=200)

    assert len(chunks) >= 2
    # The tail of the first chunk should equal the head of the second chunk
    overlap_from_first = chunks[0][-200:]
    overlap_from_second = chunks[1][:200]
    assert overlap_from_first == overlap_from_second


def test_chunk_count():
    # With chunk_size=800 and overlap=200, each step advances 600 chars.
    # For a text of length L, number of chunks = ceil((L - overlap) / (chunk_size - overlap))
    #   when L > chunk_size.
    text_length = 2600
    text = "x" * text_length
    chunk_size = 800
    overlap = 200
    step = chunk_size - overlap  # 600

    expected_count = math.ceil(text_length / step)  # ceil(2600/600) = 5
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
    assert len(chunks) == expected_count


def test_whitespace_only_chunks_excluded():
    # Text that ends with a large block of whitespace — the trailing whitespace-only
    # chunk should be excluded from the result.
    text = "Real content here." + " " * 1000
    chunks = chunk_text(text, chunk_size=800, overlap=200)

    for chunk in chunks:
        assert not chunk.isspace(), "Whitespace-only chunks should be excluded"
