from app.services.duplicate_detector import find_duplicate_candidate
from pathlib import Path
from app.schemas.resume import ResumeData, PersonalInformation
from app.services.duplicate_detector import are_same_candidate
from app.services.duplicate_detector import (
    generate_file_hash,
    find_duplicate_resume,
)


def test_generate_file_hash():

    file_content = b"Sample resume content"

    result = generate_file_hash(file_content)

    assert isinstance(result, str)
    assert len(result) == 64


def test_same_content_generates_same_hash():

    file_one = b"John Smith Python Developer"
    file_two = b"John Smith Python Developer"

    hash_one = generate_file_hash(file_one)
    hash_two = generate_file_hash(file_two)

    assert hash_one == hash_two


def test_different_content_generates_different_hash():

    file_one = b"John Smith Python Developer"
    file_two = b"David Java Developer"

    hash_one = generate_file_hash(file_one)
    hash_two = generate_file_hash(file_two)

    assert hash_one != hash_two


def test_find_existing_duplicate_resume(tmp_path):

    existing_file = tmp_path / "existing_resume.pdf"
    existing_file.write_bytes(b"John Smith Python Developer")

    new_content = b"John Smith Python Developer"

    result = find_duplicate_resume(new_content, tmp_path)

    assert result == existing_file


def test_no_duplicate_resume_found(tmp_path):

    existing_file = tmp_path / "existing_resume.pdf"
    existing_file.write_bytes(b"John Smith Python Developer")

    new_content = b"David Java Developer"

    result = find_duplicate_resume(new_content, tmp_path)

    assert result is None


def test_duplicate_detection_with_missing_directory(tmp_path):

    missing_directory = tmp_path / "missing"

    result = find_duplicate_resume(
        b"Sample resume",
        missing_directory,
    )

    assert result is None
def test_same_candidate_with_matching_email():

    first = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="JOHN@example.com",
        )
    )

    second = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="john@example.com",
        )
    )

    assert are_same_candidate(first, second) is True


def test_same_candidate_with_matching_phone_and_name():

    first = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            phone="+91 98765 43210",
        )
    )

    second = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            phone="+919876543210",
        )
    )

    assert are_same_candidate(first, second) is True


def test_different_candidates_with_different_details():

    first = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="john@example.com",
            phone="9876543210",
        )
    )

    second = ResumeData(
        personal_information=PersonalInformation(
            full_name="David Kumar",
            email="david@example.com",
            phone="9123456780",
        )
    )

    assert are_same_candidate(first, second) is False


def test_same_name_alone_is_not_duplicate():

    first = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
        )
    )

    second = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
        )
    )

    assert are_same_candidate(first, second) is False

def test_detect_same_candidate_across_stored_resume_formats(tmp_path):
    from docx import Document

    existing_resume = tmp_path / "john_resume.docx"

    document = Document()
    document.add_paragraph("John Smith")
    document.add_paragraph("Email: john@example.com")
    document.add_paragraph("Phone: +91 9876543210")
    document.save(existing_resume)

    incoming_text = """
    John Smith
    Email: john@example.com
    Phone: +91 9876543210
    """

    result = find_duplicate_candidate(
        incoming_text,
        tmp_path,
    )

    assert result == existing_resume


def test_no_candidate_duplicate_found(tmp_path):
    from docx import Document

    existing_resume = tmp_path / "john_resume.docx"

    document = Document()
    document.add_paragraph("John Smith")
    document.add_paragraph("Email: john@example.com")
    document.add_paragraph("Phone: +91 9876543210")
    document.save(existing_resume)

    incoming_text = """
    David Kumar
    Email: david@example.com
    Phone: +91 9123456780
    """

    result = find_duplicate_candidate(
        incoming_text,
        tmp_path,
    )

    assert result is None
