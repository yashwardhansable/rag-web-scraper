from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

from scraper import scrape_url
from chunker import chunk_text
from vector_store import store_chunks, query_chunks, list_sources
from llm import ask_with_context

app = FastAPI(title="RAG Web Scraper")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ScrapeRequest(BaseModel):
    url: HttpUrl


class ChatRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/sources")
def sources():
    return list_sources()


@app.post("/scrape")
def scrape(req: ScrapeRequest):
    try:
        result = scrape_url(str(req.url))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    chunks = chunk_text(result["text"])
    count = store_chunks(chunks, result["url"], result["title"])
    return {"message": f"Scraped and stored {count} chunks", "chunks": count, "title": result["title"]}


@app.post("/chat")
def chat(req: ChatRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    chunks = query_chunks(req.question)
    if not chunks:
        return {"answer": "No content has been scraped yet. Please scrape a URL first."}

    answer = ask_with_context(req.question, chunks)
    return {"answer": answer}
