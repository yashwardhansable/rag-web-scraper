import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBEDDING_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3-flash-preview"


def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Embed a list of text strings using Gemini embedding model."""
    all_embeddings = []
    for i in range(0, len(texts), 100):
        batch = texts[i : i + 100]
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        all_embeddings.extend(e.values for e in result.embeddings)
    return all_embeddings


def ask_with_context(question: str, context_chunks: list[str]) -> str:
    """Answer a question using RAG context chunks via Gemini chat model."""
    context = "\n\n---\n\n".join(context_chunks)
    prompt = (
        "You are a helpful assistant. Answer the user's question based ONLY on the "
        "provided context. If the context does not contain enough information, say so.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}"
    )
    response = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
            max_output_tokens=1024,
        ),
    )
    return response.text
