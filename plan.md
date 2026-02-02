# RAG Web Scraper MVP — Implementation Plan

## Architecture
- **Backend:** Python + FastAPI (port 8000)
- **Frontend:** React + TypeScript + Vite (port 5173, proxies `/api` → backend)
- **Vector DB:** ChromaDB (persistent on disk)
- **LLM/Embeddings:** Gemini API (`text-embedding-004` for embeddings, `gemini-3.0-flash-preview` for chat)
- **Scraping:** BeautifulSoup + requests (single page, no crawling)
- **Chunking:** Fixed-size ~800 chars with 200-char overlap

## Project Structure

```
Assignment/
├── venv/                  # Python virtual environment (gitignored)
├── backend/
│   ├── main.py              # FastAPI app + routes
│   ├── scraper.py           # URL fetch + BeautifulSoup extraction
│   ├── chunker.py           # Text → fixed-size chunks
│   ├── vector_store.py      # ChromaDB store + query
│   ├── llm.py               # Gemini embeddings + chat wrapper
│   ├── requirements.txt
│   └── .env                 # GEMINI_API_KEY (gitignored)
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Root layout
│   │   ├── App.css          # Minimal styling
│   │   ├── api.ts           # Fetch wrappers for backend
│   │   └── components/
│   │       ├── ScrapePanel.tsx  # URL input + scrape button
│   │       └── ChatPanel.tsx    # Chat messages + question input
│   ├── vite.config.ts       # Proxy /api → localhost:8000
│   └── package.json
├── chroma_data/             # ChromaDB persistence (gitignored)
└── .gitignore
```

## Backend Implementation Order

### Step 1: Setup
- Create `backend/requirements.txt` with: fastapi, uvicorn, requests, beautifulsoup4, chromadb, google-genai, python-dotenv, pydantic
- Create `backend/.env` with `GEMINI_API_KEY=<key>`
- Create a virtual environment at the project root: `python -m venv venv`
- Activate: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
- Install dependencies: `pip install -r backend/requirements.txt`
- **All further commands (pytest, uvicorn, etc.) must be run using the venv Python**

### Step 2: `backend/llm.py` — Gemini wrapper
- `get_embeddings(texts: list[str]) -> list[list[float]]` — calls `gemini-embedding-001`
"""
Property	Description
Model code
Gemini API

gemini-embedding-001

Supported data types
Input

Text

Output

Text embeddings

Token limits[*]
Input token limit

2,048

Output dimension size

Flexible, supports: 128 - 3072, Recommended: 768, 1536, 3072

Versions	
Read the model version patterns for more details.
Stable: gemini-embedding-001
Latest update	June 2025
"""
- `ask_with_context(question: str, context_chunks: list[str]) -> str` — builds RAG prompt, calls `gemini-3-flash-preview`

### Step 3: `backend/scraper.py`
- `scrape_url(url: str) -> dict` — requests.get + BeautifulSoup, strips script/style/nav, returns `{title, text, url}`

### Step 4: `backend/chunker.py`
- `chunk_text(text, chunk_size=800, overlap=200) -> list[str]` — sliding window chunker

### Step 5: `backend/vector_store.py` ✅
- `store_chunks(chunks, url, title) -> int` — embed via llm.py, upsert into ChromaDB
- `query_chunks(question, n_results=5) -> list[str]` — embed question, query ChromaDB, return top chunks
- `list_sources() -> list[dict]` — return distinct scraped URLs with titles
- Uses deterministic IDs: `sha256(url)[:16] + "_" + index`
- **Pre-deletes** all existing chunks for a URL before upserting (handles re-scrape producing fewer chunks than before)
- ChromaDB collection name: `"rag_chunks"`, similarity: `cosine`
- Persistence path: `"../chroma_data"` (relative to backend dir)
- `query_chunks` clamps `n_results` to `min(n_results, collection.count())` to avoid ChromaDB errors when fewer docs exist than requested

### Step 6: `backend/main.py` — FastAPI routes
| Method | Path | Purpose |
|--------|------|---------|
| POST | `/scrape` | Accept URL → scrape → chunk → embed → store |
| POST | `/chat` | Accept question → retrieve chunks → Gemini answer |
| GET | `/sources` | List scraped URLs |
| GET | `/health` | Health check |

CORS configured for `http://localhost:5173`.

## Frontend Implementation Order

### Step 7: Scaffold ✅
- `npm create vite@latest frontend -- --template react-ts`
- Configure `vite.config.ts` with proxy: `/api` → `http://localhost:8000`
- **Scaffolded with Vite 7 + React 19 + TypeScript 5.9** (latest as of create-vite 8.2.0)
- **Node.js engine warning:** Vite 7 officially requires Node >=20.19 or >=22.12; current environment has Node 20.16.0. Build and dev server work fine despite the warning, but upgrade Node if issues arise.
- **Proxy rewrite strips `/api` prefix:** The Vite proxy rewrites `/api/scrape` → `/scrape` on the backend. This means backend routes should **not** include an `/api` prefix — they should be `/scrape`, `/chat`, `/sources`, `/health` as defined in Step 6. The `api.ts` fetch wrappers (Step 8) should call `/api/scrape`, `/api/chat`, etc., and the proxy handles the rest.

### Step 8: `frontend/src/api.ts`
- `scrapeUrl(url)` → POST `/api/scrape`
- `askQuestion(question)` → POST `/api/chat`

### Step 9: Components
- **ScrapePanel.tsx** — URL text input + "Scrape" button, shows success/error
- **ChatPanel.tsx** — Message list (user/assistant), text input + "Ask" button, Enter to send

### Step 10: `App.tsx` + `App.css`
- Layout: title → ScrapePanel → ChatPanel
- Clean minimal CSS

## Data Flow

**Scrape:** URL → `requests.get` → BeautifulSoup extract text → chunk (800 chars) → Gemini embed → ChromaDB upsert

**Chat:** Question → Gemini embed → ChromaDB cosine search → top 5 chunks → Gemini prompt with context → answer

## Testing Strategy

### Unit Tests (`backend/tests/`)

Add `pytest` and `pytest-asyncio` to `requirements.txt`. Create `backend/tests/` with:

**`tests/test_chunker.py`** — Pure logic, no mocking needed:
- `test_empty_text` — returns empty list
- `test_short_text` — text shorter than chunk_size returns 1 chunk
- `test_overlap_works` — consecutive chunks share overlapping text
- `test_chunk_count` — for known input length, verify expected number of chunks
- `test_whitespace_only_chunks_excluded` — chunks that are only whitespace are skipped

**`tests/test_scraper.py`** — Mock `requests.get`:
- `test_scrape_extracts_title` — mock HTML with `<title>`, verify extracted
- `test_scrape_strips_scripts` — mock HTML with `<script>` tags, verify removed from text
- `test_scrape_strips_nav_footer` — mock HTML with nav/footer, verify removed
- `test_scrape_raises_on_empty_page` — mock HTML with no text content, verify ValueError
- `test_scrape_raises_on_http_error` — mock 404 response, verify exception

**`tests/test_vector_store.py`** — Mock `llm.get_embeddings`, use temp ChromaDB:
- `test_store_and_query` — store chunks, query, verify relevant chunk returned
- `test_upsert_overwrites` — store chunks for same URL twice, verify no duplicates
- `test_list_sources` — store chunks for 2 URLs, verify both listed
- `test_query_empty_db` — query with no data stored, verify empty list returned

**`tests/test_llm.py`** — Mock the Gemini client:
- `test_get_embeddings_returns_vectors` — verify list of float lists returned
- `test_ask_with_context_includes_context` — verify context is passed in the prompt

**`tests/test_api.py`** — Integration tests using FastAPI's `TestClient`:
- `test_health_endpoint` — GET `/health` returns 200
- `test_scrape_invalid_url` — POST `/scrape` with bad URL returns 400/422
- `test_scrape_success` — mock scraper + LLM, POST `/scrape`, verify 200 + chunk count
- `test_chat_no_content` — POST `/chat` before any scraping, verify graceful message
- `test_chat_with_content` — mock vector store + LLM, POST `/chat`, verify answer returned
- `test_sources_empty` — GET `/sources` with no data, verify empty list

### Run Tests
```bash
cd backend
# Use the venv Python to run tests
../venv/Scripts/python -m pytest tests/ -v
```

### Per-Step Verification (Build Iteratively)

After each implementation step, run the corresponding tests before moving on:

| Step | What to build | Test to run | Pass criteria |
|------|--------------|-------------|---------------|
| 1 | requirements.txt, .env | `pip install -r requirements.txt` | No errors |
| 2 | llm.py | `pytest tests/test_llm.py -v` | 2 tests pass |
| 3 | scraper.py | `pytest tests/test_scraper.py -v` | 5 tests pass |
| 4 | chunker.py | `pytest tests/test_chunker.py -v` | 5 tests pass |
| 5 | vector_store.py | `pytest tests/test_vector_store.py -v` | 4 tests pass |
| 6 | main.py (API) | `pytest tests/test_api.py -v` | 6 tests pass |
| 7-10 | Frontend | Manual: open browser, scrape URL, chat |

### End-to-End Smoke Test (Manual)

After all steps complete:
1. Start backend: `cd backend && uvicorn main:app --reload --port 8000`
2. Start frontend: `cd frontend && npm run dev`
3. Open `http://localhost:5173`
4. Scrape `https://en.wikipedia.org/wiki/Table_tennis` → verify success message with chunk count
5. Ask "What are the basic rules of table tennis?" → verify contextual answer
6. Ask "Who invented table tennis?" → verify different contextual answer
7. Restart backend → ask another question → verify persistence works
8. Scrape a second URL → ask about it → verify multi-source works

### Iterative Improvement Cycle

After MVP is working end-to-end, improve in this order:

1. **Retrieval quality** — Adjust chunk_size/overlap, test with different values, compare answer quality
2. **Scraping robustness** — Try different websites, handle edge cases (redirects, encoding issues)
3. **UI polish** — Loading states, error messages, show source URLs in chat answers
4. **Prompt tuning** — Refine the RAG prompt in `llm.py` to get better answers
5. **Multiple URL support** — Show list of scraped sources, ability to delete

Each improvement: write a failing test (or manual test case) → implement fix → verify → commit.

## .gitignore
```
backend/.env
venv/
chroma_data/
frontend/node_modules/
frontend/dist/
__pycache__/
*.pyc
```
