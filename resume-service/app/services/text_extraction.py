import pymupdf
from fastapi import HTTPException
from docx import Document
from io import BytesIO

def extract_text_from_pdf(file_content: bytes) -> str:
    try:
        with pymupdf.open(stream=file_content, filetype="pdf") as document:

            extracted_text = ""

            for page in document:
                extracted_text += page.get_text()

            if not extracted_text.strip():
                raise HTTPException(
                    status_code=422,
                    detail="No readable text found in PDF"
                )

            return extracted_text

    except Exception as error:
        if isinstance(error, HTTPException):
            raise

        raise HTTPException(
            status_code=400,
            detail="Unable to read the PDF file"
        ) from error
def extract_text_from_docx(file_content: bytes) -> str:
    try:
        document = Document(BytesIO(file_content))

        extracted_text = []

        # Extract paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                extracted_text.append(paragraph.text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:
                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                ]

                if row_text:
                    extracted_text.append(" | ".join(row_text))

        result = "\n".join(extracted_text)

        if not result.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in DOCX"
            )

        return result

    except Exception as error:
        if isinstance(error, HTTPException):
            raise

        raise HTTPException(
            status_code=400,
            detail="Unable to read the DOCX file"
        ) from error        