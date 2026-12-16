
from pathlib import Path
from docx import Document
import pytest

from app.schemas.resume import ResumeData, PersonalInformation
from app.services import candidate_index
def create_test_resume(file_path: Path):
    """
    Create a sample DOCX resume for testing.
    """

    document = Document()

    document.add_paragraph("John Smith")
    document.add_paragraph("Email: john@example.com")
    document.add_paragraph("Phone: +91 9876543210")
    document.add_paragraph("Skills: Python, FastAPI")

    document.save(file_path)

@pytest.fixture
def temporary_database(tmp_path, monkeypatch):
    """
    Use a temporary SQLite database for each test.
    """

    database_path = tmp_path / "test_candidates.db"

    monkeypatch.setattr(
        candidate_index,
        "DATABASE_PATH",
        database_path,
    )

    candidate_index.initialize_database()

    return database_path


def test_database_initialization(temporary_database):
    assert temporary_database.exists()


def test_save_and_find_candidate_by_email(temporary_database):
    resume_path = Path("storage/resumes/john.pdf")

    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="john@example.com",
        )
    )

    candidate_index.save_candidate(resume_path, resume)

    search_resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="JOHN@example.com",
        )
    )

    result = candidate_index.find_candidate_duplicate(search_resume)

    assert result == resume_path


def test_save_and_find_candidate_by_phone_and_name(temporary_database):
    resume_path = Path("storage/resumes/john.pdf")

    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            phone="+91 98765 43210",
        )
    )

    candidate_index.save_candidate(resume_path, resume)

    search_resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            phone="+919876543210",
        )
    )

    result = candidate_index.find_candidate_duplicate(search_resume)

    assert result == resume_path


def test_no_duplicate_candidate_found(temporary_database):
    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="David Kumar",
            email="david@example.com",
            phone="9123456780",
        )
    )

    result = candidate_index.find_candidate_duplicate(resume)

    assert result is None


def test_candidate_without_identity_details(temporary_database):
    resume = ResumeData()

    result = candidate_index.find_candidate_duplicate(resume)

    assert result is None
def test_index_existing_resumes(temporary_database, tmp_path):
    storage_dir = tmp_path / "resumes"
    storage_dir.mkdir()

    resume_path = storage_dir / "john.docx"

    create_test_resume(resume_path)

    result = candidate_index.index_existing_resumes(storage_dir)

    assert result == 1

    search_resume = ResumeData(
        personal_information=PersonalInformation(
            email="john@example.com",
        )
    )

    duplicate = candidate_index.find_candidate_duplicate(search_resume)

    assert duplicate == resume_path
def test_index_existing_resumes_only_once(temporary_database, tmp_path):
    storage_dir = tmp_path / "resumes"
    storage_dir.mkdir()

    resume_path = storage_dir / "john.docx"

    create_test_resume(resume_path)

    first_result = candidate_index.index_existing_resumes(storage_dir)
    second_result = candidate_index.index_existing_resumes(storage_dir)

    assert first_result == 1
    assert second_result == 0
def test_index_existing_resumes_with_missing_directory(
    temporary_database,
    tmp_path,
):
    storage_dir = tmp_path / "missing_resumes"

    result = candidate_index.index_existing_resumes(storage_dir)

    assert result == 0
    assert not storage_dir.exists()    
def test_index_existing_resumes_skips_unsupported_files(
    temporary_database,
    tmp_path,
):
    storage_dir = tmp_path / "resumes"
    storage_dir.mkdir()

    unsupported_file = storage_dir / "notes.txt"
    unsupported_file.write_text("This is not a resume.")

    result = candidate_index.index_existing_resumes(storage_dir)

    assert result == 0    