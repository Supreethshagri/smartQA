import os
from supabase import create_client, Client


def get_client() -> Client:
    return create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))


def store_document(name: str, chunks: list[str], embeddings: list[list[float]]) -> dict:
    """Store a document and its chunks with embeddings in Supabase."""
    client = get_client()

    # Insert document
    doc = client.table("documents").insert({"name": name}).execute()
    doc_id = doc.data[0]["id"]

    # Insert chunks with embeddings
    rows = [
        {
            "document_id": doc_id,
            "content": chunk,
            "embedding": emb,
            "chunk_index": i,
        }
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings))
    ]
    client.table("chunks").insert(rows).execute()

    return {"document_id": doc_id, "name": name, "total_chunks": len(chunks)}


def search_chunks(query_embedding: list[float], document_id: str, top_k: int = 4) -> list[dict]:
    """Find the most similar chunks to the query using pgvector cosine similarity."""
    client = get_client()

    result = client.rpc(
        "match_chunks",
        {
            "query_embedding": query_embedding,
            "filter_doc_id": document_id,
            "match_count": top_k,
        },
    ).execute()

    return result.data
