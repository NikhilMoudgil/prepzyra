"""Extract text from PDF files, one entry per page.

Page numbers are 1-based, so citations can point to the page a student sees.
Scanned PDFs have no text layer and are rejected until OCR is added.
"""

from dataclasses import dataclass

import pymupdf


class ExtractionError(Exception):
    """The file cannot be read, or it contains no extractable text.

    The message is safe to show to the student.
    """


@dataclass(frozen=True)
class PageText:
    page_number: int  # 1-based
    text: str


def extract_pdf(path: str) -> list[PageText]:
    """Return the text of every page in the PDF at ``path``.

    Raises ExtractionError if the file is not a readable PDF, is password
    protected, or has no text on any page (for example, a scanned document).
    """
    try:
        doc = pymupdf.open(path)
    except Exception as exc:
        raise ExtractionError("This file could not be opened as a PDF.") from exc

    with doc:
        if doc.needs_pass:
            raise ExtractionError("Password-protected PDFs are not supported.")

        pages = [
            PageText(page_number=index + 1, text=page.get_text())
            for index, page in enumerate(doc)
        ]

    if not any(page.text.strip() for page in pages):
        raise ExtractionError(
            "No text found. Scanned PDFs need OCR, which is not supported yet."
        )

    return pages
