
import hashlib
from pathlib import Path
from typing import Optional
from app.schemas.resume import ResumeData
from app.services.text_extraction import (
    extract_text_from_pdf,
    extract_text_from_docx,
)
from app.services.resume_parser import parse_resume
def generate_file_hash(file_content: bytes) -> str:
    """
    Generate a SHA-256 hash for uploaded file content.
    """

    return hashlib.sha256(file_content).hexdigest()


def find_duplicate_resume(
    file_content: bytes,
    storage_dir: Path,
) -> Optional[Path]:
    """
    Find an existing resume with identical file content.

    Returns the existing file path if a duplicate is found.
    Otherwise, returns None.
    """

    incoming_hash = generate_file_hash(file_content)

    if not storage_dir.exists():
        return None

    for existing_file in storage_dir.iterdir():

        if not existing_file.is_file():
            continue

        try:
            existing_content = existing_file.read_bytes()
        except OSError:
            continue

        existing_hash = generate_file_hash(existing_content)

        if incoming_hash == existing_hash:
            return existing_file

    return None

def are_same_candidate(
    first: ResumeData,
    second: ResumeData,
) -> bool:
    """
    Compare two parsed resumes to identify
    whether they likely belong to the same candidate.
    """

    first_personal = first.personal_information
    second_personal = second.personal_information

    # Normalize email addresses
    first_email = (
        first_personal.email.strip().casefold()
        if first_personal.email
        else None
    )

    second_email = (
        second_personal.email.strip().casefold()
        if second_personal.email
        else None
    )

    # Matching email is a strong identity signal
    if first_email and second_email:
        if first_email == second_email:
            return True

    # Normalize phone numbers by removing formatting
    first_phone = (
        "".join(filter(str.isdigit, first_personal.phone))
        if first_personal.phone
        else None
    )

    second_phone = (
        "".join(filter(str.isdigit, second_personal.phone))
        if second_personal.phone
        else None
    )

    # Normalize candidate names
    first_name = (
        " ".join(first_personal.full_name.split()).casefold()
        if first_personal.full_name
        else None
    )

    second_name = (
        " ".join(second_personal.full_name.split()).casefold()
        if second_personal.full_name
        else None
    )

    # Phone and name must both match
    if (
        first_phone
        and second_phone
        and first_name
        and second_name
        and first_phone == second_phone
        and first_name == second_name
    ):
        return True

    return False
def parse_stored_resume(file_path: Path) -> Optional[ResumeData]:
    """
    Extract and parse an existing stored resume.
    """

    try:
        file_content = file_path.read_bytes()
    except OSError:
        return None

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        extracted_text = extract_text_from_pdf(file_content)

    elif extension == ".docx":
        extracted_text = extract_text_from_docx(file_content)

    else:
        return None

    return parse_resume(extracted_text)

def find_duplicate_candidate(
    extracted_text: str,
    storage_dir: Path,
) -> Optional[Path]:
    """
    Find an existing resume belonging to the same candidate,
    even if the uploaded and stored formats are different.
    """

    # Parse the newly uploaded resume
    incoming_resume = parse_resume(extracted_text)

    if not storage_dir.exists():
        return None

    # Check every previously stored resume
    for existing_file in storage_dir.iterdir():

        if not existing_file.is_file():
            continue

        # Parse the existing resume
        existing_resume = parse_stored_resume(existing_file)

        if existing_resume is None:
            continue

        # Compare candidate information
        if are_same_candidate(incoming_resume, existing_resume):
            return existing_file

    return None
