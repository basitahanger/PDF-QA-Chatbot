# Assignment 2 — PDF Question Answering Chatbot Using Python

## Description

A terminal chatbot that reads a PDF and answers your question by showing
the most relevant passage from it, with the page number.

## Features

- PDF text extraction, page by page
- Basic text cleaning and splitting into chunks
- TF-IDF vectorization
- Cosine similarity matching
- Terminal-based question answering
- PDF page references

## Libraries used

- PyMuPDF (reads the PDF)
- scikit-learn (TF-IDF and cosine similarity)

## Installation

Python 3.10 or later is needed. Run these inside the project folder.

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS or Linux
```

Install the libraries:

```bash
pip install -r requirements.txt
```

## Running the application

```bash
python main.py
```

When asked for a PDF file path, type:

```text
data/sample.pdf
```

Type `exit` to quit.

## How it works

1. `pdf_reader.py` extracts the text and splits it into chunks of up to 50 words.
2. `chatbot.py` turns the chunks into TF-IDF vectors once.
3. Each question is turned into a vector and compared with every chunk.
4. The chunk with the highest score is shown.

## Example questions

- What is Python?
- What are the features of Python?
- What are the applications of Python?
- What is a variable?
- What is a function?

## Limitations

- It retrieves text from the PDF and does not write new answers.
- It matches words, not meaning, so accuracy varies.
- One shared word is enough to return a passage, even if it is off topic.
- Different word forms (function and functions) do not match each other.
- Follow-up questions without context may not work.
- Scanned or image-based PDFs are not supported.
- One PDF is processed at a time.
