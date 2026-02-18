import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv(override=True)

from lib.pdf_parser import extract_text
from lib.chunker import chunk_text
from lib.embeddings import get_embeddings, get_embedding
from lib.supabase_store import store_document, search_chunks
from lib.groq_llm import ask

app = FastAPI(title="SmartQ&A API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Return detailed errors instead of generic 500."""
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "detail": traceback.format_exc()},
    )


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload a PDF/TXT file, chunk it, embed it, and store in Supabase."""
    if not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(400, "Only PDF and TXT files are supported.")

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(400, "File size must be under 10MB.")

    try:
        text = extract_text(content, file.filename)
    except Exception as e:
        raise HTTPException(400, f"Failed to parse file: {e}")

    if not text.strip():
        raise HTTPException(400, "No text found in the file.")

    chunks = chunk_text(text)
    embeddings = get_embeddings(chunks)
    result = store_document(file.filename, chunks, embeddings)

    return {
        **result,
        "preview": text[:200],
    }


class AskRequest(BaseModel):
    question: str
    document_id: str


@app.post("/ask")
async def ask_question(req: AskRequest):
    """Ask a question about an uploaded document using RAG."""
    query_embedding = get_embedding(req.question)
    chunks = search_chunks(query_embedding, req.document_id)

    if not chunks:
        raise HTTPException(404, "No matching content found. Was the document uploaded?")

    answer = ask(req.question, chunks)

    return {
        "answer": answer,
        "sources": [{"content": c["content"][:150], "similarity": round(c["similarity"], 3)} for c in chunks],
    }
