CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100
MAX_TEXT_LENGTH = 50000  # ~50 pages of text
MAX_CHUNKS = 50


def chunk_text(text: str) -> list[str]:
    """Split text into overlapping chunks of ~CHUNK_SIZE characters."""
    text = text.strip()
    if not text:
        return []

    # Truncate very large documents
    if len(text) > MAX_TEXT_LENGTH:
        text = text[:MAX_TEXT_LENGTH]

    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks = []
    start = 0

    while start < len(text) and len(chunks) < MAX_CHUNKS:
        end = start + CHUNK_SIZE

        # Try to break at a paragraph, sentence, or word boundary
        if end < len(text):
            for sep in ["\n\n", "\n", ". ", " "]:
                pos = text.rfind(sep, start, end)
                if pos > start:
                    end = pos + len(sep)
                    break

        chunks.append(text[start:end].strip())
        start = end - CHUNK_OVERLAP

    return [c for c in chunks if c]
