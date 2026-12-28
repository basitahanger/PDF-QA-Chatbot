from pathlib import Path

import pymupdf as fitz
import pytest
from fastapi.testclient import TestClient

from api import app
from chatbot import NO_ANSWER

client = TestClient(app)
SAMPLE = (Path(__file__).parent.parent / "data" / "sample.pdf").read_bytes()


def upload(data, name="sample.pdf"):
    return client.post("/api/upload", files={"file": (name, data, "application/pdf")})


def ask(document_id, question):
    return client.post("/api/ask", json={"document_id": document_id, "question": question})


def blank_pdf(**save_options):
    pdf = fitz.open()
    pdf.new_page()
    return pdf.tobytes(**save_options)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_upload_ask_and_delete():
    response = upload(SAMPLE)
    assert response.status_code == 201
    doc = response.json()
    assert doc["pages"] >= 1 and doc["chunks"] >= 1

    answer = ask(doc["document_id"], "What is Python?").json()
    assert answer["found"] and answer["page"] >= 1
    assert ask(doc["document_id"], "zzzqqq").json()["answer"] == NO_ANSWER
    assert ask(doc["document_id"], "   ").status_code == 400

    assert client.delete(f"/api/document/{doc['document_id']}").status_code == 200
    assert ask(doc["document_id"], "What is Python?").status_code == 404


@pytest.mark.parametrize("data,name,status", [
    (b"hello", "notes.txt", 415),
    (b"hello", "fake.pdf", 415),
    (b"%PDF-1.7 broken", "broken.pdf", 422),
    (blank_pdf(), "blank.pdf", 422),
    (blank_pdf(encryption=fitz.PDF_ENCRYPT_AES_256, user_pw="x", owner_pw="y"), "locked.pdf", 422),
    (b"%PDF" + b"0" * (10 * 1024 * 1024), "big.pdf", 413),
])
def test_rejected_uploads(data, name, status):
    assert upload(data, name).status_code == status


def test_invalid_document_id():
    assert ask("nope", "hi").status_code == 404
    assert client.delete("/api/document/nope").status_code == 404
