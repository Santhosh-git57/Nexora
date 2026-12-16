import pymupdf
import pytest
from io import BytesIO
from docx import Document

from app.services.text_extraction import (
    extract_text_from_pdf,
    extract_text_from_docx
)


def create_test_pdf():
    document = pymupdf.open()

    page = document.new_page()
    page.insert_text(
        (50, 50),
        "Candidate Name: John Smith"
    )
    page.insert_text(
        (50, 80),
        "Skills: Python, FastAPI"
    )

    pdf_content = document.tobytes()
    document.close()

    return pdf_content


def create_test_docx():
    document = Document()

    document.add_paragraph(
        "Candidate Name: John Smith"
    )

    document.add_paragraph(
        "Skills: Python, FastAPI"
    )

    file_stream = BytesIO()
    document.save(file_stream)

    return file_stream.getvalue()


def test_extract_text_from_pdf():
    pdf_content = create_test_pdf()

    result = extract_text_from_pdf(pdf_content)

    assert "John Smith" in result
    assert "Python" in result


def test_extract_text_from_docx():
    docx_content = create_test_docx()

    result = extract_text_from_docx(docx_content)

    assert "John Smith" in result
    assert "Python" in result


def test_invalid_pdf():
    with pytest.raises(Exception):
        extract_text_from_pdf(b"This is not a PDF")


def test_empty_docx():
    document = Document()

    file_stream = BytesIO()
    document.save(file_stream)

    with pytest.raises(Exception):
        extract_text_from_docx(file_stream.getvalue())