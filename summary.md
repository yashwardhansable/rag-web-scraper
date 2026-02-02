# RAG Web Scraper MVP

A full-stack Retrieval-Augmented Generation (RAG) application that scrapes web content and lets users ask contextual questions about it using Google Gemini AI.

## What It Does

1. **Scrape** any webpage by entering its URL
2. The app extracts text, splits it into chunks, and stores vector embeddings in ChromaDB
3. **Ask questions** about the scraped content and get AI-generated answers grounded in the actual page content

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| Frontend | React 19, TypeScript, Vite |
| Vector DB | ChromaDB (persistent, cosine similarity) |
| LLM / Embeddings | Google Gemini API (`gemini-embedding-001`, `gemini-3-flash-preview`) |
| Scraping | BeautifulSoup, requests |

## Project Structure

```
Assignment/
├── backend/
│   ├── main.py            # FastAPI app with 4 routes
│   ├── scraper.py         # URL fetch + text extraction
│   ├── chunker.py         # Fixed-size text chunker (800 chars, 200 overlap)
│   ├── vector_store.py    # ChromaDB persistence + similarity queries
│   ├── llm.py             # Gemini embeddings + RAG chat wrapper
│   ├── requirements.txt
│   ├── .env               # GEMINI_API_KEY (not tracked in git)
│   └── tests/             # 22 unit + integration tests
├── frontend/
│   ├── src/
│   │   ├── App.tsx        # Root layout (header + panels)
│   │   ├── api.ts         # Backend API fetch wrappers
│   │   └── components/
│   │       ├── ScrapePanel.tsx   # URL input + scrape button
│   │       └── ChatPanel.tsx     # Chat messages + question input
│   ├── vite.config.ts     # Dev proxy /api -> backend
│   └── package.json
├── chroma_data/           # ChromaDB storage (not tracked in git)
└── plan.md                # Implementation plan
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/scrape` | Scrape a URL, chunk text, embed, and store |
| POST | `/chat` | Ask a question, retrieve relevant chunks, get AI answer |
| GET | `/sources` | List all scraped URLs with titles |
| GET | `/health` | Health check |

## Data Flow

**Scraping:**
URL &rarr; fetch page &rarr; extract text (strip scripts/nav/footer) &rarr; chunk into 800-char segments &rarr; generate Gemini embeddings &rarr; store in ChromaDB

**Chatting:**
Question &rarr; embed with Gemini &rarr; cosine similarity search in ChromaDB &rarr; retrieve top 5 chunks &rarr; send chunks + question to Gemini chat &rarr; return contextual answer

## Testing

22 tests across 5 test files covering chunking logic, scraper extraction, LLM integration, vector store operations, and API endpoints.

```bash
cd backend
python -m pytest tests/ -v
```

---

## How to Run

### Prerequisites

- **Python 3.10+**
- **Node.js 20.19+** (or 22.12+)
- **A Google Gemini API key** (get one at [Google AI Studio](https://aistudio.google.com/))

### 1. Clone the repository

```bash
git clone <repository-url>
cd Assignment
```

### 2. Backend setup

```bash
# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 3. Configure the API key

Create a file at `backend/.env` with your Gemini API key:

```
GEMINI_API_KEY="your-api-key-here"
```

### 4. Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

### 5. Frontend setup (new terminal)

```bash
cd frontend
npm install
```

### 6. Start the frontend

```bash
npm run dev
```

The app will open at `http://localhost:5173`.

### 7. Use the app

1. Paste a URL into the scrape panel and click **Scrape**
2. Wait for the success message showing how many chunks were stored
3. Type a question about the scraped content in the chat panel and press **Ask**
4. The AI will respond with an answer based on the page content

### Running Tests

```bash
cd backend

# Activate the virtual environment first, then:
python -m pytest tests/ -v
```

All 22 tests should pass. Tests use mocks for external API calls so no Gemini API key is needed to run them.
