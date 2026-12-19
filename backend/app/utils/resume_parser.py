import hashlib
import re
from io import BytesIO
from pathlib import Path

import pymupdf
from docx import Document


MAX_RESUME_SIZE = 5 * 1024 * 1024

EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
)


def parse_resume(filename: str, content: bytes):

    if not content:
        raise ValueError("Empty resume file")

    if len(content) > MAX_RESUME_SIZE:
        raise ValueError("Resume exceeds 5 MB limit")

    extension = Path(filename).suffix.lower()
    pages = []

    if extension == ".pdf":

        with pymupdf.open(
            stream=content,
            filetype="pdf"
        ) as document:

            if document.needs_pass:
                raise ValueError("Password-protected PDF")

            for index, page in enumerate(document):
                pages.append({
                    "page_number": index + 1,
                    "text": page.get_text(sort=True)
                })

    elif extension == ".docx":

        document = Document(BytesIO(content))

        parts = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        for table in document.tables:
            for row in table.rows:
                parts.extend(
                    cell.text for cell in row.cells
                    if cell.text.strip()
                )

        pages.append({
            "page_number": None,
            "text": "\n".join(parts)
        })

    else:
        raise ValueError("Only PDF and DOCX are supported")

    raw_text = "\n\n".join(
        page["text"] for page in pages
    ).strip()

    if not raw_text:
        raise ValueError(
            "No extractable text found. Scanned files require OCR."
        )

    emails = {
        email.lower()
        for email in EMAIL_PATTERN.findall(raw_text)
    }

    email = next(iter(emails)) if len(emails) == 1 else None

    return {
        "filename": filename,
        "file_type": extension[1:],
        "raw_text": raw_text,
        "page_texts": pages,
        "page_count": len(pages) if extension == ".pdf" else None,
        "file_hash": hashlib.sha256(content).hexdigest(),
        "email": email,
        "extraction_status": "COMPLETED"
    }
