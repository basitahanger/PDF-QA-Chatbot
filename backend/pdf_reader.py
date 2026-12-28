import re
from pathlib import Path

import pymupdf as fitz

# Maximum number of words in one chunk
CHUNK_SIZE = 50


def check_file(file_path):
    # Returns an error message, or an empty string if the path is fine
    path = Path(file_path)

    if not path.is_file():
        return "File not found. Please enter a valid PDF path."

    if path.suffix.lower() != ".pdf":
        return "Please enter a valid PDF file."

    return ""


def clean_text(text):
    # Turn every run of spaces and newlines into one space
    return re.sub(r"\s+", " ", text).strip()


def split_text(text):
    # Split after a full stop, question mark or exclamation mark
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    current_words = []

    for sentence in sentences:
        words = sentence.split()

        # Start a new chunk if this sentence does not fit
        if current_words and len(current_words) + len(words) > CHUNK_SIZE:
            chunks.append(" ".join(current_words))
            current_words = []

        current_words.extend(words)

        # Cut very long text that has no punctuation
        while len(current_words) > CHUNK_SIZE:
            chunks.append(" ".join(current_words[:CHUNK_SIZE]))
            current_words = current_words[CHUNK_SIZE:]

    # Keep the last chunk
    if current_words:
        chunks.append(" ".join(current_words))

    return chunks


def read_pdf(file_path):
    # Returns a list like [{"text": "...", "page": 1}, ...]
    chunks = []

    try:
        document = fitz.open(file_path)
    except fitz.FileDataError:
        return chunks

    # A password protected PDF cannot be read
    if document.needs_pass:
        document.close()
        return chunks

    page_number = 1
    for page in document:
        text = clean_text(page.get_text())

        for part in split_text(text):
            chunks.append({"text": part, "page": page_number})

        page_number = page_number + 1

    document.close()
    return chunks
