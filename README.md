# SmartQ&A — AI-Powered Document Q&A

Upload any PDF or text document and ask questions about it. Powered by RAG (Retrieval Augmented Generation).

## Architecture

```
Upload: PDF/TXT → Extract text → Chunk (1000 chars) → Embed (HuggingFace) → Store in Supabase pgvector
Query:  Question → Embed → Similarity search → Top 4 chunks → Groq LLM → Answer
```

## Tech Stack

| Layer | Tech | Cost |
|-------|------|------|
| Frontend | Streamlit | Free |
| Backend | FastAPI | Free |
| Database | Supabase (PostgreSQL + pgvector) | Free |
| LLM | Groq (Llama 3.1 8B Instant) | Free |
| Embeddings | HuggingFace Inference API (all-MiniLM-L6-v2) | Free |

## Quick Start

```bash
pip install -r requirements.txt
python run.py
```

This starts both FastAPI and Streamlit in one command. Open http://localhost:8501.

## Setup

1. Clone the repo
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your API keys:
   - **HuggingFace**: https://huggingface.co/settings/tokens (enable "Inference Providers" permission)
   - **Groq**: https://console.groq.com/keys
   - **Supabase**: Project Settings > API
4. Run:
   ```bash
   python run.py
   ```

## How It Works

1. **Upload** — PDF/TXT is parsed, split into overlapping 1000-char chunks, embedded via HuggingFace, and stored in Supabase with pgvector.
2. **Ask** — Your question is embedded, compared against stored chunks using cosine similarity, and the top 4 most relevant chunks are retrieved.
3. **Answer** — Retrieved chunks + your question are sent to Groq's Llama 3.1 model, which generates an answer grounded in the document.

## What I'd Add in Production

- Authentication (Supabase Auth)
- Multiple document support per user
- Streaming responses
- Citation highlighting in the original document
- Persistent conversation history
- Rate limiting and input validation
- Deployment on Railway/Render with managed Supabase
