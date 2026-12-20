import pymupdf
import pytest

from pipeline.extract import ExtractionError, extract_pdf


def make_pdf(path, page_texts):
    """Create a PDF with one page per entry. An empty string makes a blank page."""
    doc = pymupdf.open()
    for text in page_texts:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return str(path)


def test_extracts_text_with_one_based_page_numbers(tmp_path):
    path = make_pdf(tmp_path / "notes.pdf", ["Binary search needs sorted data.", "Stacks are LIFO."])

    pages = extract_pdf(path)

    assert [p.page_number for p in pages] == [1, 2]
    assert "Binary search" in pages[0].text
    assert "Stacks are LIFO" in pages[1].text


def test_blank_pdf_is_rejected_as_scanned(tmp_path):
    path = make_pdf(tmp_path / "scan.pdf", ["", ""])

    with pytest.raises(ExtractionError, match="Scanned PDFs need OCR"):
        extract_pdf(path)


def test_partly_blank_pdf_keeps_all_pages(tmp_path):
    path = make_pdf(tmp_path / "mixed.pdf", ["Trees and graphs.", ""])

    pages = extract_pdf(path)

    assert len(pages) == 2
    assert pages[1].text.strip() == ""


def test_non_pdf_file_is_rejected(tmp_path):
    path = tmp_path / "fake.pdf"
    path.write_bytes(b"this is not a pdf")

    with pytest.raises(ExtractionError, match="could not be opened as a PDF"):
        extract_pdf(str(path))
