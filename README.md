# PDF QA Chatbot

A web app that answers a question by showing the most relevant passage of your PDF and its page number. It **retrieves** text using TF-IDF and cosine similarity. It does not generate AI answers, and it needs no API key.

## Features
- Drag-and-drop or browse PDF upload (10 MB limit) with progress
- Document details: filename, pages, text chunks, status
- Chat with history, page references, question starters, Enter to send, Shift + Enter for a new line
- Clear messages for wrong, corrupted, locked or text-free PDFs and an offline backend
- Responsive layout

## Technology
React 18, Vite, Axios, CSS / FastAPI, Uvicorn, PyMuPDF, scikit-learn, pytest

## Architecture and folders
The browser (React, port 5173) talks to the API (FastAPI, port 8000) over HTTP.

```text
PDF-QA-Chatbot/
  backend/
    api.py          routes, validation, in-memory sessions
    pdf_reader.py   original extraction, cleaning, chunking (unchanged)
    chatbot.py      original TF-IDF and cosine similarity (unchanged)
    requirements.txt, pytest.ini
    tests/test_api.py
    data/sample.pdf
  frontend/
    index.html, vite.config.js, package.json, .env.example
    src/  main.jsx, App.jsx, styles.css
          components/Upload.jsx, components/Chat.jsx
          services/api.js   all backend calls
```

## How it works
1. The PDF is saved to a temporary file, read with PyMuPDF, then deleted.
2. Text is cleaned and split into chunks of up to 50 words, each tagged with its page.
3. TF-IDF vectors are built once and kept in memory under a random document ID.
4. Each question is compared with every chunk; the best match is returned. A score of 0 gives the no-answer message.

## API
| Method | Path | Request | Success response |
|---|---|---|---|
| GET | `/api/health` | none | `{"status":"ok"}` |
| POST | `/api/upload` | multipart field `file` | 201: `document_id, filename, pages, chunks, status` |
| POST | `/api/ask` | JSON `document_id, question` (max 500 characters) | `answer, page, found` |
| DELETE | `/api/document/{document_id}` | none | `{"deleted":true}` |

Errors are `{"detail":"message"}` with status 400 (empty question), 404 (unknown document), 413 (too large), 415 (not a PDF), 422 (unreadable PDF or invalid request) or 500.

## Installation and running (Windows)
You need Python 3.10+ and Node.js 20+. Use two terminals, both starting in `PDF-QA-Chatbot`.

### Backend (terminal 1)
PowerShell:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn api:app --reload --port 8000
```
If activation is blocked, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first.

Git Bash:
```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn api:app --reload --port 8000
```

### Frontend (terminal 2, PowerShell or Git Bash)
```bash
cd frontend
npm install
npm run dev
```
The browser opens http://localhost:5173.

To use another backend address, copy `.env.example` to `.env`, edit `VITE_API_URL`, and restart Vite. To allow another frontend address, set the backend variable `ALLOWED_ORIGINS` (comma separated).

## Using the app
Wait for "Backend connected", add a PDF (try `backend/data/sample.pdf`), then ask a question. "New document" clears the session.

## Testing
With the backend environment active, inside `backend`:
```bash
python -m pytest
```
Check the frontend build inside `frontend` with `npm run build`.

## Limitations
- Matches words, not meaning; "function" and "functions" differ. One shared word can return an off-topic passage.
- No follow-up context; no scanned or image-only PDFs (no OCR).
- One document per browser tab; refreshing the page clears it.
- Sessions live in memory, are lost when the backend restarts, and only the newest 20 are kept.
- Built for local use: there is no login or rate limiting.
