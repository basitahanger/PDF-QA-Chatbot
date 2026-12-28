"""FastAPI layer around the original PDF reader and TF-IDF chatbot."""
import logging
import os
import tempfile
import uuid
from pathlib import Path

import pymupdf as fitz
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from chatbot import get_answer, prepare_chatbot
from pdf_reader import read_pdf

MAX_BYTES = 10 * 1024 * 1024  # 10 MB upload limit
MAX_DOCUMENTS = 20            # oldest session is dropped after this
documents = {}                # in memory only: lost when the server restarts

app = FastAPI(title="PDF QA Chatbot")


@app.middleware("http")
async def hide_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logging.exception("Unexpected error")
        return JSONResponse({"detail": "Something went wrong on the server."}, 500)


# Added last so that CORS headers are also present on error responses
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
app.add_middleware(CORSMiddleware, allow_origins=origins.split(","),
                   allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(RequestValidationError)
async def bad_request(request, error):
    return JSONResponse({"detail": "Invalid request. Check the question (500 characters at most)."}, 422)


class Question(BaseModel):
    document_id: str = Field(max_length=64)
    question: str = Field(max_length=500)



def inspect_pdf(data):
    """Return the page count, or raise a clear error for unreadable files."""
    try:
        pdf = fitz.open(stream=data, filetype="pdf")
    except fitz.FileDataError:
        raise HTTPException(
            422,
            "This PDF is corrupted or empty and cannot be opened."
        )

    try:
        if pdf.needs_pass:
            raise HTTPException(
                422,
                "This PDF is password-protected. Remove the password and try again."
            )

        if not pdf.is_pdf:
            raise HTTPException(
                422,
                "This file is not a valid PDF."
            )

        return pdf.page_count

    finally:
        pdf.close()



@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/upload", status_code=201)
def upload(file: UploadFile = File(...)):
    name = Path(file.filename or "").name  # display only, never used as a path
    if not name.lower().endswith(".pdf"):
        raise HTTPException(415, "Only PDF files are accepted.")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The PDF is larger than 10 MB.")
    if b"%PDF" not in data[:1024]:
        raise HTTPException(415, "This file is not a valid PDF.")

    # delete=False lets PyMuPDF reopen the file on Windows
    temp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    try:
        temp.write(data)
        temp.close()
        pages = inspect_pdf(data)
        chunks = read_pdf(temp.name)
    finally:
        temp.close()
        os.remove(temp.name)

    vectorizer, vectors = prepare_chatbot(chunks) if chunks else (None, None)
    if vectorizer is None:
        raise HTTPException(422, "No readable text found. Scanned or image-only PDFs are not supported.")

    if len(documents) >= MAX_DOCUMENTS:
        documents.pop(next(iter(documents)))
    document_id = uuid.uuid4().hex
    documents[document_id] = (chunks, vectorizer, vectors)
    return {"document_id": document_id, "filename": name, "pages": pages,
            "chunks": len(chunks), "status": "ready"}


def find_document(document_id):
    if document_id not in documents:
        raise HTTPException(404, "Document session not found. Please upload the PDF again.")
    return documents[document_id]


@app.post("/api/ask")
def ask(body: Question):
    question = body.question.strip()
    if not question:
        raise HTTPException(400, "Please enter a question.")
    answer, page = get_answer(question, *find_document(body.document_id))
    return {"answer": answer, "page": page, "found": page is not None}


@app.delete("/api/document/{document_id}")
def delete_document(document_id: str):
    find_document(document_id)
    documents.pop(document_id, None)
    return {"deleted": True}
