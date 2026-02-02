def chunk_text(text: str, chunk_size: int = 800, overlap: int = 200) -> list[str]:
    """Split text into fixed-size chunks with overlap using a sliding window."""
    if not text or text.isspace():
        return []

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]

        if not chunk.isspace():
            chunks.append(chunk)

        # Advance by (chunk_size - overlap), ensuring we always move forward
        start += chunk_size - overlap

    return chunks
