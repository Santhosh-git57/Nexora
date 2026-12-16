
from io import BytesIO

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app.main import app
from app.routes import resume as resume_routes
from app.services import candidate_index
import app.main as main_module


# --------------------------------------------------
# TEST RESUME CREATION
# --------------------------------------------------

def create_test_resume(
    email="john@example.com",
    name="John Smith",
):
    """Create a DOCX resume in memory."""

    document = Document()

    document.add_paragraph(name)
    document.add_paragraph("Python Developer")
    document.add_paragraph(f"Email: {email}")
    document.add_paragraph("Phone: +91 9876543210")
    document.add_paragraph("Skills: Python, FastAPI, MySQL")

    file_content = BytesIO()
    document.save(file_content)

    return file_content.getvalue()


# --------------------------------------------------
# TEST CLIENT FIXTURE
# --------------------------------------------------

@pytest.fixture
def client(tmp_path, monkeypatch):
    """Create an isolated API testing environment."""

    storage_dir = tmp_path / "resumes"
    database_path = tmp_path / "test_candidates.db"

    monkeypatch.setattr(
        resume_routes,
        "STORAGE_DIR",
        storage_dir,
    )

    monkeypatch.setattr(
        candidate_index,
        "DATABASE_PATH",
        database_path,
    )

    # Prevent startup from indexing real project resumes.
    monkeypatch.setattr(
        main_module,
        "index_existing_resumes",
        lambda storage_dir: 0,
    )

    with TestClient(app) as test_client:
        yield test_client


# --------------------------------------------------
# 1. VALID DOCX UPLOAD
# --------------------------------------------------

def test_successful_docx_upload(client, tmp_path):

    resume_content = create_test_resume()

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "john_resume.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "processed"
    assert result["resume_id"]

    stored_files = list(
        (tmp_path / "resumes").glob("*.docx")
    )

    assert len(stored_files) == 1


# --------------------------------------------------
# 2. EXACT DUPLICATE FILE DETECTION
# --------------------------------------------------

def test_duplicate_file_upload(client):

    resume_content = create_test_resume()

    first_response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "john_resume.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    second_response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "john_resume.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


# --------------------------------------------------
# 3. DUPLICATE CANDIDATE DETECTION
# --------------------------------------------------

def test_duplicate_candidate_upload(client):

    first_resume = create_test_resume(
        email="john@example.com",
        name="John Smith",
    )

    second_resume = create_test_resume(
        email="john@example.com",
        name="John Smith",
    )

    first_response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "john_resume.docx",
                first_resume,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    second_response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "john_updated_resume.docx",
                second_resume,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409


# --------------------------------------------------
# 4. UNSUPPORTED FILE FORMAT
# --------------------------------------------------

def test_unsupported_file_format(client):

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "resume.txt",
                b"This is a text file",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only PDF and DOCX files are allowed"
    )


# --------------------------------------------------
# 5. EMPTY FILE VALIDATION
# --------------------------------------------------

def test_empty_file_upload(client):

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "empty.docx",
                b"",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Uploaded file is empty"
    )


# --------------------------------------------------
# 6. FILE SIZE VALIDATION
# --------------------------------------------------

def test_file_size_exceeds_limit(client):

    oversized_content = b"A" * (
        resume_routes.MAX_FILE_SIZE + 1
    )

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "large_resume.docx",
                oversized_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 413


# --------------------------------------------------
# 7. INVALID PDF VALIDATION
# --------------------------------------------------

def test_invalid_pdf_upload(client):

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "invalid.pdf",
                b"This is not a valid PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invalid PDF file"
    )


# --------------------------------------------------
# 8. INVALID DOCX VALIDATION
# --------------------------------------------------

def test_invalid_docx_upload(client):

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "invalid.docx",
                b"This is not a valid DOCX file",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invalid DOCX file"
    )

# --------------------------------------------------
# 9. API RESPONSE PRIVACY VALIDATION
# --------------------------------------------------

def test_upload_response_does_not_expose_extracted_text(client):

    resume_content = create_test_resume()

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "privacy_test.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    assert "extracted_text" not in response_data
    assert "John Smith" not in str(response_data)
    assert "john@example.com" not in str(response_data)

# --------------------------------------------------
# 10. DATABASE FAILURE AND FILE CLEANUP
# --------------------------------------------------

# --------------------------------------------------
# 10. DATABASE FAILURE AND FILE CLEANUP
# --------------------------------------------------

def test_database_failure_removes_stored_resume(
    client,
    monkeypatch,
    tmp_path,
):
    resume_content = create_test_resume(
        email="failure@example.com",
        name="Failure Test",
    )

    def simulate_database_failure(
        resume_path,
        parsed_resume,
    ):
        raise RuntimeError("Simulated database failure")

    # Patch the function where the route actually uses it.
    monkeypatch.setattr(
        resume_routes,
        "save_candidate",
        simulate_database_failure,
    )

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "failure_test.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Could not store resume information"
    )

    stored_files = list(
        (tmp_path / "resumes").glob("*")
    )

    assert len(stored_files) == 0

    resume_content = create_test_resume(
        email="failure@example.com",
        name="Failure Test",
    )

    def simulate_database_failure(
        resume_path,
        parsed_resume,
    ):
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        candidate_index,
        "save_candidate",
        simulate_database_failure,
    )

    response = client.post(
        "/api/v1/resumes/upload",
        files={
            "file": (
                "failure_test.docx",
                resume_content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Could not store resume information"
    )

    stored_files = list(
        (tmp_path / "resumes").glob("*")
    )

    assert len(stored_files) == 0

def test_download_existing_resume(client):
    from uuid import uuid4

    resume_id = str(uuid4())

    resume_file = (
        resume_routes.STORAGE_DIR
        / f"{resume_id}.docx"
    )

    resume_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    resume_file.write_bytes(b"test resume content")

    response = client.get(
        f"/api/v1/resumes/{resume_id}/download"
    )

    assert response.status_code == 200
    assert response.content == b"test resume content"


def test_download_nonexistent_resume(client):
    from uuid import uuid4

    resume_id = str(uuid4())

    response = client.get(
        f"/api/v1/resumes/{resume_id}/download"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Resume not found"


def test_download_invalid_resume_id(client):

    response = client.get(
        "/api/v1/resumes/invalid-id/download"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid resume ID"
    