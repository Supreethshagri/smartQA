import os
from huggingface_hub import InferenceClient

HF_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _get_client() -> InferenceClient:
    return InferenceClient(token=os.getenv("HF_API_KEY"))


def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a batch of texts using HuggingFace Inference API."""
    client = _get_client()
    result = client.feature_extraction(texts, model=HF_MODEL)
    return result.tolist()


def get_embedding(text: str) -> list[float]:
    """Generate embedding for a single text."""
    client = _get_client()
    result = client.feature_extraction(text, model=HF_MODEL)
    return result.tolist()
