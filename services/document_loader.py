"""
Document loader service.
Supports reading requirement documents from PDF and Markdown files.
"""

import os

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".md"}


def load_document(file_path: str) -> str:
    """Load a document and return its raw text.

    Supports: .pdf (via pypdf) and .md (plain-text read).
    Raises FileNotFoundError or ValueError on bad input.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Document not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return _load_pdf(file_path)
    if ext == ".md":
        return _load_markdown(file_path)

    raise ValueError(
        f"Unsupported file format: '{ext}'. Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
    )


def _load_pdf(file_path: str) -> str:
    """Extract text from every page of a PDF file."""
    reader = PdfReader(file_path)
    pages = [
        page.extract_text().strip()
        for page in reader.pages
        if page.extract_text()
    ]
    if not pages:
        raise ValueError("PDF contains no extractable text.")
    return "\n\n".join(pages)


def _load_markdown(file_path: str) -> str:
    """Read a Markdown file as plain text."""
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    if not text.strip():
        raise ValueError("Markdown file is empty.")
    return text
