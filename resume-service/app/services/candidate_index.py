import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Optional

from app.schemas.resume import ResumeData

from app.services.text_extraction import (
    extract_text_from_pdf,
    extract_text_from_docx,
)

from app.services.resume_parser import parse_resume


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE_PATH = (
    Path(__file__).resolve().parents[2]
    / "storage"
    / "candidate_index.db"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_database_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# NORMALIZE RESUME FILE PATH
# ==========================================

def normalize_resume_path(file_path) -> str:
    """
    Convert relative and absolute paths referring to
    the same file into one consistent path.
    """

    return os.path.normcase(
        str(Path(file_path).expanduser().resolve())
    )


# ==========================================
# SEARCH HELPER
# ==========================================

def contains_whole_word(text, keyword: str) -> bool:
    """
    Match a complete word or phrase instead of
    matching a substring inside another word.

    Examples:
        git matches Git
        git does not match GitHub
        git does not match Git/GitHub
        python matches Python
    """

    if not text or not keyword:
        return False

    # Treat "/" as part of a joined term too.
    # This prevents "git" from matching the "Git" in "Git/GitHub".
    pattern = (
        r"(?<![\w/])"
        + re.escape(keyword)
        + r"(?![\w/])"
    )

    return re.search(
        pattern,
        str(text).casefold(),
    ) is not None


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def serialize_values(values):
    if not values:
        return None

    cleaned_values = [
        str(value).strip()
        for value in values
        if value is not None and str(value).strip()
    ]

    return json.dumps(cleaned_values) if cleaned_values else None


def get_resume_details(resume: ResumeData):
    personal = resume.personal_information

    full_name = (
        " ".join(personal.full_name.split())
        if personal.full_name
        else None
    )

    email = (
        personal.email.strip().casefold()
        if personal.email
        else None
    )

    normalized_phone = (
        "".join(filter(str.isdigit, personal.phone))
        if personal.phone
        else None
    )

    skills = ", ".join(resume.skills) if resume.skills else None

    work_experience = resume.work_experience or []
    education = resume.education or []
    internships = resume.internships or []

    job_titles = serialize_values([
        item.job_title for item in work_experience
    ])

    companies = serialize_values([
        item.company_name for item in work_experience
    ])

    education_degrees = serialize_values([
        item.degree for item in education
    ])

    education_institutions = serialize_values([
        item.institution for item in education
    ])

    specializations = serialize_values([
        item.specialization for item in education
    ])

    graduation_years = serialize_values([
        item.graduation_year for item in education
    ])

    internship_organizations = serialize_values([
        item.organization for item in internships
    ])

    internship_roles = serialize_values([
        item.role for item in internships
    ])

    internship_durations = serialize_values([
        item.duration for item in internships
    ])

    internship_responsibilities = serialize_values([
        responsibility
        for item in internships
        for responsibility in item.responsibilities
    ])

    return {
        "full_name": full_name,
        "email": email,
        "normalized_phone": normalized_phone,
        "skills": skills,
        "location": personal.location,
        "professional_headline": resume.professional_headline,
        "total_experience_years": resume.total_experience_years,
        "job_titles": job_titles,
        "companies": companies,
        "education_degrees": education_degrees,
        "education_institutions": education_institutions,
        "specializations": specializations,
        "graduation_years": graduation_years,
        "internship_organizations": internship_organizations,
        "internship_roles": internship_roles,
        "internship_durations": internship_durations,
        "internship_responsibilities": internship_responsibilities,
    }


# ==========================================
# DATABASE INITIALIZATION AND MIGRATIONS
# ==========================================

def initialize_database():
    connection = get_database_connection()

    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_path TEXT NOT NULL UNIQUE,
                full_name TEXT,
                email TEXT,
                normalized_phone TEXT,
                skills TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        new_columns = {
            "skills": "TEXT",
            "location": "TEXT",
            "professional_headline": "TEXT",
            "total_experience_years": "REAL",
            "job_titles": "TEXT",
            "companies": "TEXT",
            "education_degrees": "TEXT",
            "education_institutions": "TEXT",
            "specializations": "TEXT",
            "graduation_years": "TEXT",
            "internship_organizations": "TEXT",
            "internship_roles": "TEXT",
            "internship_durations": "TEXT",
            "internship_responsibilities": "TEXT",
        }

        columns = connection.execute(
            "PRAGMA table_info(candidates)"
        ).fetchall()

        existing_columns = {
            column["name"] for column in columns
        }

        for column_name, column_type in new_columns.items():
            if column_name not in existing_columns:
                connection.execute(
                    f"ALTER TABLE candidates ADD COLUMN "
                    f"{column_name} {column_type}"
                )

        connection.commit()

    finally:
        connection.close()


# ==========================================
# SAVE CANDIDATE INFORMATION
# ==========================================

def save_candidate(
    resume_path: Path,
    resume: ResumeData,
):
    details = get_resume_details(resume)

    stored_path = str(resume_path)

    connection = get_database_connection()

    try:
        existing_rows = connection.execute(
            """
            SELECT id, resume_path
            FROM candidates
            """
        ).fetchall()

        existing_id = None

        normalized_new_path = normalize_resume_path(resume_path)

        for row in existing_rows:
            try:
                if normalize_resume_path(row["resume_path"]) == normalized_new_path:
                    existing_id = row["id"]
                    break
            except (OSError, ValueError):
                continue

        if existing_id is not None:
            connection.execute(
                """
                UPDATE candidates
                SET
                    full_name = ?,
                    email = ?,
                    normalized_phone = ?,
                    skills = ?,
                    location = ?,
                    professional_headline = ?,
                    total_experience_years = ?,
                    job_titles = ?,
                    companies = ?,
                    education_degrees = ?,
                    education_institutions = ?,
                    specializations = ?,
                    graduation_years = ?,
                    internship_organizations = ?,
                    internship_roles = ?,
                    internship_durations = ?,
                    internship_responsibilities = ?
                WHERE id = ?
                """,
                (
                    details["full_name"],
                    details["email"],
                    details["normalized_phone"],
                    details["skills"],
                    details["location"],
                    details["professional_headline"],
                    details["total_experience_years"],
                    details["job_titles"],
                    details["companies"],
                    details["education_degrees"],
                    details["education_institutions"],
                    details["specializations"],
                    details["graduation_years"],
                    details["internship_organizations"],
                    details["internship_roles"],
                    details["internship_durations"],
                    details["internship_responsibilities"],
                    existing_id,
                ),
            )

        else:
            connection.execute(
                """
                INSERT INTO candidates (
                    resume_path,
                    full_name,
                    email,
                    normalized_phone,
                    skills,
                    location,
                    professional_headline,
                    total_experience_years,
                    job_titles,
                    companies,
                    education_degrees,
                    education_institutions,
                    specializations,
                    graduation_years,
                    internship_organizations,
                    internship_roles,
                    internship_durations,
                    internship_responsibilities
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    stored_path,
                    details["full_name"],
                    details["email"],
                    details["normalized_phone"],
                    details["skills"],
                    details["location"],
                    details["professional_headline"],
                    details["total_experience_years"],
                    details["job_titles"],
                    details["companies"],
                    details["education_degrees"],
                    details["education_institutions"],
                    details["specializations"],
                    details["graduation_years"],
                    details["internship_organizations"],
                    details["internship_roles"],
                    details["internship_durations"],
                    details["internship_responsibilities"],
                ),
            )

        connection.commit()

    finally:
        connection.close()


# ==========================================
# FIND EXISTING CANDIDATE
# ==========================================

def find_candidate_duplicate(
    resume: ResumeData,
) -> Optional[Path]:

    personal = resume.personal_information

    email = (
        personal.email.strip().casefold()
        if personal.email and personal.email.strip()
        else None
    )

    phone = (
        "".join(filter(str.isdigit, personal.phone))
        if personal.phone
        else None
    )

    full_name = (
        " ".join(personal.full_name.split()).casefold()
        if personal.full_name and personal.full_name.strip()
        else None
    )

    location = (
        " ".join(personal.location.split()).casefold()
        if personal.location and personal.location.strip()
        else None
    )

    # No usable identity information
    if not email and not (phone and full_name) and not (
        full_name and location
    ):
        return None

    connection = get_database_connection()

    try:
        result = connection.execute(
            """
            SELECT resume_path
            FROM candidates
            WHERE
                (? IS NOT NULL AND email = ?)
                OR
                (
                    ? IS NOT NULL
                    AND ? IS NOT NULL
                    AND normalized_phone = ?
                    AND LOWER(TRIM(full_name)) = ?
                )
                OR
                (
                    email IS NULL
                    AND normalized_phone IS NULL
                    AND ? IS NOT NULL
                    AND ? IS NOT NULL
                    AND LOWER(TRIM(full_name)) = ?
                    AND LOWER(TRIM(location)) = ?
                )
            LIMIT 1
            """,
            (
                email,
                email,
                phone,
                full_name,
                phone,
                full_name,
                full_name,
                location,
                full_name,
                location,
            ),
        ).fetchone()

        if result is None:
            return None

        return Path(result["resume_path"])

    finally:
        connection.close()

# ==========================================
# INDEX EXISTING RESUMES
# ==========================================

def index_existing_resumes(
    storage_dir: Path,
) -> int:

    initialize_database()

    indexed_count = 0

    if not storage_dir.exists():
        return indexed_count

    connection = get_database_connection()

    try:
        existing_rows = connection.execute(
            """
            SELECT id, resume_path
            FROM candidates
            ORDER BY id ASC
            """
        ).fetchall()

    finally:
        connection.close()

    existing_paths = {}

    for row in existing_rows:
        try:
            normalized_existing_path = normalize_resume_path(
                row["resume_path"]
            )

            existing_paths.setdefault(
                normalized_existing_path,
                row["id"],
            )

        except (OSError, ValueError):
            continue

    for file_path in storage_dir.iterdir():

        if not file_path.is_file():
            continue

        extension = file_path.suffix.lower()

        if extension not in {".pdf", ".docx"}:
            continue

        try:
            normalized_path = normalize_resume_path(file_path)

            existing_id = existing_paths.get(normalized_path)

            file_content = file_path.read_bytes()

            if extension == ".pdf":
                extracted_text = extract_text_from_pdf(file_content)
            else:
                extracted_text = extract_text_from_docx(file_content)

            parsed_resume = parse_resume(extracted_text)
            details = get_resume_details(parsed_resume)

            if existing_id is not None:

                connection = get_database_connection()

                try:
                    connection.execute(
                        """
                        UPDATE candidates
                        SET
                            full_name = COALESCE(?, full_name),
                            email = COALESCE(?, email),
                            normalized_phone = COALESCE(
                                ?, normalized_phone
                            ),
                            skills = COALESCE(?, skills),
                            location = ?,
                            professional_headline = ?,
                            total_experience_years = ?,
                            job_titles = ?,
                            companies = ?,
                            education_degrees = ?,
                            education_institutions = ?,
                            specializations = ?,
                            graduation_years = ?,
                            internship_organizations = ?,
                            internship_roles = ?,
                            internship_durations = ?,
                            internship_responsibilities = ?
                        WHERE id = ?
                        """,
                        (
                            details["full_name"],
                            details["email"],
                            details["normalized_phone"],
                            details["skills"],
                            details["location"],
                            details["professional_headline"],
                            details["total_experience_years"],
                            details["job_titles"],
                            details["companies"],
                            details["education_degrees"],
                            details["education_institutions"],
                            details["specializations"],
                            details["graduation_years"],
                            details["internship_organizations"],
                            details["internship_roles"],
                            details["internship_durations"],
                            details["internship_responsibilities"],
                            existing_id,
                        ),
                    )

                    connection.commit()

                finally:
                    connection.close()

            else:
                save_candidate(file_path, parsed_resume)

                existing_paths[normalized_path] = None

                indexed_count += 1

        except Exception as error:
            print(
                f"Could not index {file_path.name}: {error}"
            )
            continue

    return indexed_count


# ==========================================
# GET ALL CANDIDATES
# ==========================================

def get_all_candidates():

    connection = get_database_connection()

    try:
        results = connection.execute(
            """
            SELECT
                id,
                resume_path,
                full_name,
                email,
                normalized_phone,
                created_at
            FROM candidates
            ORDER BY id DESC
            """
        ).fetchall()

        return [
            {
                "id": row["id"],
                "resume_id": Path(row["resume_path"]).stem,
                "full_name": row["full_name"],
                "email": row["email"],
                "phone": row["normalized_phone"],
                "created_at": row["created_at"],
            }
            for row in results
        ]

    finally:
        connection.close()


# ==========================================
# GET CANDIDATE BY ID
# ==========================================

def get_candidate_by_id(candidate_id: int):

    connection = get_database_connection()

    try:
        row = connection.execute(
            """
            SELECT
                id,
                resume_path,
                full_name,
                email,
                normalized_phone,
                created_at,
                skills,
                location,
                professional_headline,
                total_experience_years,
                job_titles,
                companies,
                education_degrees,
                education_institutions,
                specializations,
                graduation_years,
                internship_organizations,
                internship_roles,
                internship_durations,
                internship_responsibilities
            FROM candidates
            WHERE id = ?
            """,
            (candidate_id,),
        ).fetchone()

        if row is None:
            return None

        def parse_json(value):
            if value is None:
                return None

            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value

        return {
            "id": row["id"],
            "resume_path": row["resume_path"],
            "resume_id": Path(row["resume_path"]).stem,
            "full_name": row["full_name"],
            "email": row["email"],
            "phone": row["normalized_phone"],
            "created_at": row["created_at"],

            "location": row["location"],
            "professional_headline": row["professional_headline"],
            "total_experience_years": row["total_experience_years"],

            "skills": parse_json(row["skills"]),
            "job_titles": parse_json(row["job_titles"]),
            "companies": parse_json(row["companies"]),

            "education_degrees": parse_json(row["education_degrees"]),
            "education_institutions": parse_json(row["education_institutions"]),
            "specializations": parse_json(row["specializations"]),
            "graduation_years": parse_json(row["graduation_years"]),

            "internship_organizations": parse_json(row["internship_organizations"]),
            "internship_roles": parse_json(row["internship_roles"]),
            "internship_durations": parse_json(row["internship_durations"]),
            "internship_responsibilities": parse_json(row["internship_responsibilities"]),
        }

    finally:
        connection.close()

# ==========================================
# DELETE CANDIDATE BY ID
# ==========================================

def delete_candidate_by_id(candidate_id: int):

    connection = get_database_connection()

    try:
        row = connection.execute(
            """
            SELECT
                id,
                resume_path,
                full_name,
                email,
                normalized_phone,
                created_at
            FROM candidates
            WHERE id = ?
            """,
            (candidate_id,),
        ).fetchone()

        if row is None:
            return None

        candidate = {
            "id": row["id"],
            "resume_path": row["resume_path"],
            "resume_id": Path(row["resume_path"]).stem,
            "full_name": row["full_name"],
            "email": row["email"],
            "phone": row["normalized_phone"],
            "created_at": row["created_at"],
        }

        connection.execute(
            """
            DELETE FROM candidates
            WHERE id = ?
            """,
            (candidate_id,),
        )

        connection.commit()

        return candidate

    finally:
        connection.close()


# ==========================================
# SEARCH CANDIDATES
# ==========================================

def search_candidates(keyword: str):
    """
    Search candidates by name, email, phone, skills,
    work experience and internship details.

    If the keyword exists as an exact skill in at least
    one candidate record, this is treated as a skill search.
    This prevents a skill search from also matching the
    same term inside internship descriptions.

    Duplicate records pointing to the same physical
    resume are returned only once.
    """

    keyword = " ".join(
        keyword.strip().casefold().split()
    )

    if not keyword:
        return []

    search_phone = "".join(
        filter(str.isdigit, keyword)
    )

    connection = get_database_connection()

    try:
        results = connection.execute(
            """
            SELECT
                id,
                resume_path,
                full_name,
                email,
                normalized_phone,
                skills,
                job_titles,
                companies,
                internship_organizations,
                internship_roles,
                internship_durations,
                internship_responsibilities,
                created_at
            FROM candidates
            ORDER BY id DESC
            """
        ).fetchall()

        candidates = []

        seen_resume_paths = set()

        # If the keyword exists as an exact skill in at least one
        # candidate record, treat this search as a skill search.
        # In that case, do not include matches from descriptions,
        # responsibilities, job titles, or internship details.
        keyword_is_skill = any(
            keyword in {
                skill.strip().casefold()
                for skill in (row["skills"] or "").split(",")
                if skill.strip()
            }
            for row in results
        )

        for row in results:

            try:
                normalized_path = normalize_resume_path(
                    row["resume_path"]
                )
            except (OSError, ValueError):
                normalized_path = os.path.normcase(
                    str(row["resume_path"])
                )

            if normalized_path in seen_resume_paths:
                continue

            seen_resume_paths.add(normalized_path)

            candidate_name = (
                row["full_name"] or ""
            ).casefold()

            candidate_email = (
                row["email"] or ""
            ).casefold()

            candidate_phone = (
                row["normalized_phone"] or ""
            )

            candidate_skills = {
                skill.strip().casefold()
                for skill in (row["skills"] or "").split(",")
                if skill.strip()
            }

            searchable_fields = [
                row["job_titles"],
                row["companies"],
                row["internship_organizations"],
                row["internship_roles"],
                row["internship_durations"],
                row["internship_responsibilities"],
            ]

            experience_match = (
                False
                if keyword_is_skill
                else any(
                    contains_whole_word(field, keyword)
                    for field in searchable_fields
                )
            )

            name_match = contains_whole_word(
                candidate_name,
                keyword,
            )

            email_match = contains_whole_word(
                candidate_email,
                keyword,
            )

            phone_match = (
                len(search_phone) >= 7
                and bool(candidate_phone)
                and candidate_phone.endswith(search_phone)
            )

            skill_match = keyword in candidate_skills

            if (
                name_match
                or email_match
                or phone_match
                or skill_match
                or experience_match
            ):
                candidates.append({
                    "id": row["id"],
                    "resume_id": Path(row["resume_path"]).stem,
                    "full_name": row["full_name"],
                    "email": row["email"],
                    "phone": row["normalized_phone"],
                    "skills": row["skills"],
                    "created_at": row["created_at"],
                })

        return candidates

    finally:
        connection.close()


# ==========================================
# SEARCH CANDIDATES BY MULTIPLE SKILLS
# ==========================================

def search_candidates_by_skills(skills: list[str]):
    """
    Find candidates who have all requested skills.

    Multiple skills use AND matching.

    Duplicate records pointing to the same physical
    resume are returned only once.
    """

    if not skills:
        return []

    requested_skills = list(dict.fromkeys(
        skill.strip().casefold()
        for skill in skills
        if skill and skill.strip()
    ))

    if not requested_skills:
        return []

    connection = get_database_connection()

    try:
        results = connection.execute(
            """
            SELECT
                id,
                resume_path,
                full_name,
                email,
                normalized_phone,
                skills,
                created_at
            FROM candidates
            ORDER BY id DESC
            """
        ).fetchall()

        candidates = []
        seen_resume_paths = set()

        for row in results:

            candidate_skills = {
                skill.strip().casefold()
                for skill in (row["skills"] or "").split(",")
                if skill.strip()
            }

            # Candidate must have ALL requested skills.
            if not all(
                skill in candidate_skills
                for skill in requested_skills
            ):
                continue

            # Normalize the path to identify duplicate
            # records pointing to the same physical resume.
            try:
                normalized_path = normalize_resume_path(
                    row["resume_path"]
                )
            except (OSError, ValueError):
                normalized_path = os.path.normcase(
                    str(row["resume_path"])
                )

            if normalized_path in seen_resume_paths:
                continue

            seen_resume_paths.add(normalized_path)

            candidates.append({
                "id": row["id"],
                "resume_id": Path(row["resume_path"]).stem,
                "full_name": row["full_name"],
                "email": row["email"],
                "phone": row["normalized_phone"],
                "skills": row["skills"],
                "created_at": row["created_at"],
            })

        return candidates

    finally:
        connection.close()
