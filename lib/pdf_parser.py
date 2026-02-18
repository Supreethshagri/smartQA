import io
from PyPDF2 import PdfReader


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract text from a PDF or TXT file."""
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()

    if filename.lower().endswith(".txt"):
        return file_bytes.decode("utf-8").strip()

    raise ValueError(f"Unsupported file type: {filename}")
