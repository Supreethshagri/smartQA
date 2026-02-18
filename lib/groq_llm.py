import os
from groq import Groq

MODEL = "llama-3.1-8b-instant"


def ask(question: str, context_chunks: list[dict]) -> str:
    """Send a question + retrieved context to Groq and return the answer."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    # Build context from retrieved chunks
    context = "\n\n".join(
        f"[Source {i+1}]: {chunk['content']}"
        for i, chunk in enumerate(context_chunks)
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant that answers questions based ONLY on the "
                "provided document context. If the answer is not in the context, say "
                "\"I couldn't find that information in the document.\" "
                "Cite which source(s) you used. Be concise and clear."
            ),
        },
        {
            "role": "user",
            "content": f"Context:\n{context}\n\nQuestion: {question}",
        },
    ]

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=1024,
    )

    return response.choices[0].message.content
