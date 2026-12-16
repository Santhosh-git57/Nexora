
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
)
from fastapi.responses import FileResponse

from pathlib import Path
from uuid import uuid4, UUID
from io import BytesIO
from zipfile import ZipFile, BadZipFile
import logging

from app.services.text_extraction import (
    extract_text_from_pdf,
    extract_text_from_docx,
)

from app.services.resume_parser import parse_resume

from app.services.duplicate_detector import (
    find_duplicate_resume,
)

from app.services.candidate_index import (
    find_candidate_duplicate,
    save_candidate,
    get_all_candidates,
    get_candidate_by_id,
    delete_candidate_by_id,
    search_candidates,
    search_candidates_by_skills,
)


router = APIRouter()

logger = logging.getLogger(__name__)


# ==========================================
# STORAGE CONFIGURATION
# ==========================================

STORAGE_DIR = (
    Path(__file__).resolve().parents[2]
    / "storage"
    / "resumes"
)

MAX_FILE_SIZE = 10 * 1024 * 1024


# ==========================================
# UPLOAD RESUME
# ==========================================

@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):

    # 1. Validate file extension
    extension = Path(file.filename or "").suffix.lower()

    if extension not in [".pdf", ".docx"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed",
        )

    # 2. Read uploaded file
    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    # 3. Validate file size
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit",
        )

    # 4. Validate PDF or DOCX structure
    if extension == ".pdf":

        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file",
            )

    elif extension == ".docx":

        try:
            with ZipFile(BytesIO(content)) as document:

                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml",
                }

                if not required_files.issubset(
                    document.namelist()
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid DOCX document",
                    )

        except BadZipFile:
            raise HTTPException(
                status_code=400,
                detail="Invalid DOCX file",
            )

    # 5. Check exact file duplicates
    duplicate_file = find_duplicate_resume(
        content,
        STORAGE_DIR,
    )

    if duplicate_file is not None:
        raise HTTPException(
            status_code=409,
            detail="Duplicate resume file detected",
        )

    # 6. Extract resume text
    if extension == ".pdf":
        extracted_text = extract_text_from_pdf(content)
    else:
        extracted_text = extract_text_from_docx(content)

    # 7. Parse resume
    parsed_resume = parse_resume(extracted_text)

    # 8. Check candidate duplicates
    duplicate_candidate = find_candidate_duplicate(
        parsed_resume,
    )

    if duplicate_candidate is not None:
        raise HTTPException(
            status_code=409,
            detail="Resume from this candidate already exists",
        )

    # 9. Generate unique resume ID
    resume_id = str(uuid4())

    stored_filename = f"{resume_id}{extension}"

    # 10. Create storage directory
    STORAGE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_path = STORAGE_DIR / stored_filename

    # 11. Store resume and candidate information
    try:

        with file_path.open("xb") as destination:
            destination.write(content)

        save_candidate(
            file_path,
            parsed_resume,
        )

    except Exception:

        logger.exception(
            "Failed to store resume: %s",
            stored_filename,
        )

        try:
            if file_path.exists():
                file_path.unlink()

        except OSError:

            logger.exception(
                "Failed to clean up resume file: %s",
                stored_filename,
            )

        raise HTTPException(
            status_code=500,
            detail="Could not store resume information",
        )

    return {
        "message": "Resume uploaded and processed successfully",
        "resume_id": resume_id,
        "original_filename": file.filename,
        "stored_filename": stored_filename,
        "file_type": extension,
        "size_bytes": len(content),
        "status": "processed",
    }


# ==========================================
# DOWNLOAD RESUME
# ==========================================

@router.get("/{resume_id}/download")
def download_resume(resume_id: str):

    # 1. Validate and normalize resume ID
    try:
        normalized_resume_id = str(UUID(resume_id))

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID",
        )

    # 2. Locate the resume
    matching_files = [
        STORAGE_DIR / f"{normalized_resume_id}.pdf",
        STORAGE_DIR / f"{normalized_resume_id}.docx",
    ]

    file_path = next(
        (
            path
            for path in matching_files
            if path.is_file()
        ),
        None,
    )

    # 3. Check whether resume exists
    if file_path is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found",
        )

    # 4. Determine file type
    media_type = (
        "application/pdf"
        if file_path.suffix.lower() == ".pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

    # 5. Return original resume
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=file_path.name,
    )


# ==========================================
# GET ALL CANDIDATES
# ==========================================

@router.get("/candidates")
def retrieve_all_candidates():
    """
    Retrieve all candidates stored in the database.
    """

    candidates = get_all_candidates()

    return {
        "total_candidates": len(candidates),
        "candidates": candidates,
    }


# ==========================================
# GET CANDIDATE BY ID
# ==========================================

@router.get("/candidates/{candidate_id}")
def retrieve_candidate_by_id(candidate_id: int):
    """
    Retrieve a single candidate using their database ID.
    """

    candidate = get_candidate_by_id(candidate_id)

    if candidate is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        )

    return {
        "message": "Candidate retrieved successfully",
        "candidate": candidate,
    }


# ==========================================
# DELETE CANDIDATE BY ID
# ==========================================

@router.delete("/candidates/{candidate_id}")
def remove_candidate_by_id(candidate_id: int):
    """
    Delete a candidate and their stored resume file.
    """

    candidate = get_candidate_by_id(candidate_id)

    if candidate is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found",
        )

    resume_path = Path(candidate["resume_path"])

    if resume_path.exists():
        resume_path.unlink()

    deleted_candidate = delete_candidate_by_id(
        candidate_id
    )

    return {
        "message": "Candidate and resume deleted successfully",
        "candidate": deleted_candidate,
    }


# ==========================================
# SEARCH CANDIDATES
# ==========================================

@router.get("/search")
def search_candidates_api(keyword: str):
    """
    Search candidates by name, email, phone number, or skills.
    """

    if not keyword.strip():
        raise HTTPException(
            status_code=400,
            detail="Search keyword cannot be empty",
        )

    candidates = search_candidates(keyword)

    return {
        "keyword": keyword,
        "total_results": len(candidates),
        "candidates": candidates,
    }


# ==========================================
# SEARCH CANDIDATES BY MULTIPLE SKILLS
# ==========================================

@router.get("/search/skills")
def search_candidates_by_skills_api(skills: str):
    """
    Search candidates who have all the requested skills.
    """

    requested_skills = [
        skill.strip()
        for skill in skills.split(",")
        if skill.strip()
    ]

    if not requested_skills:
        raise HTTPException(
            status_code=400,
            detail="At least one skill must be provided",
        )

    candidates = search_candidates_by_skills(
        requested_skills
    )

    return {
        "skills": requested_skills,
        "total_results": len(candidates),
        "candidates": candidates,
    }
