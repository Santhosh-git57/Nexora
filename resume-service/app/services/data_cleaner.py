
import re
from typing import Optional, Any

from app.schemas.resume import ResumeData


# =========================================================
# 1. BASIC TEXT CLEANING
# =========================================================

def clean_text(value: Optional[str]) -> Optional[str]:
    """Remove unnecessary whitespace from text."""

    if value is None:
        return None

    cleaned = " ".join(value.split())

    return cleaned or None


def clean_name(name: Optional[str]) -> Optional[str]:
    """Normalize whitespace without changing name capitalization."""

    return clean_text(name)


# =========================================================
# 2. EMAIL CLEANING AND VALIDATION
# =========================================================

def clean_email(email: Optional[str]) -> Optional[str]:
    """Normalize an email address."""

    if not email:
        return None

    return email.strip().lower() or None


def validate_email(email: Optional[str]) -> bool:
    """Check whether an email has a basic valid format."""

    if not email:
        return False

    pattern = (
        r"^[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )

    return bool(re.fullmatch(pattern, email))


# =========================================================
# 3. PHONE CLEANING AND VALIDATION
# =========================================================


def clean_phone(phone: Optional[str]) -> Optional[str]:
    if not phone:
        return None

    phone = " ".join(phone.split())

    # Remove punctuation while preserving spaces and a leading +
    cleaned_phone = re.sub(r"[^\d+\s]", "", phone)

    return cleaned_phone or None



def validate_phone(phone: Optional[str]) -> bool:
    """Perform a basic phone number length check."""

    if not phone:
        return False

    digits = re.sub(r"\D", "", phone)

    return 7 <= len(digits) <= 15


# =========================================================
# 4. SKILL CLEANING
# =========================================================

def clean_skills(skills: list[str]) -> list[str]:
    """Remove empty and duplicate skills."""

    cleaned_skills = []
    seen_skills = set()

    for skill in skills:
        if not isinstance(skill, str):
            continue

        skill = clean_text(skill)

        if not skill:
            continue

        normalized_skill = skill.casefold()

        if normalized_skill not in seen_skills:
            seen_skills.add(normalized_skill)
            cleaned_skills.append(skill)

    return cleaned_skills


# =========================================================
# 5. LIST CLEANING
# =========================================================

def clean_text_list(items: list[str]) -> list[str]:
    """Clean text lists and remove duplicate entries."""

    cleaned_items = []
    seen_items = set()

    for item in items:
        if not isinstance(item, str):
            continue

        cleaned_item = clean_text(item)

        if not cleaned_item:
            continue

        normalized = cleaned_item.casefold()

        if normalized not in seen_items:
            seen_items.add(normalized)
            cleaned_items.append(cleaned_item)

    return cleaned_items


# =========================================================
# 6. DICTIONARY CLEANING
# =========================================================

def clean_dictionary(value: Any) -> Any:
    """
    Clean strings inside dictionaries and lists.

    Preserve numbers, booleans, and other non-string values.
    """

    if isinstance(value, str):
        return clean_text(value)

    if isinstance(value, dict):
        return {
            key: clean_dictionary(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            clean_dictionary(item)
            for item in value
        ]

    return value


# =========================================================
# 7. COMPLETE RESUME CLEANING
# =========================================================

def clean_resume_data(resume: ResumeData) -> ResumeData:
    """
    Clean the complete ResumeData object.

    This includes personal information, education,
    work experience, projects, certifications,
    internships, achievements, languages and custom sections.

    Returns a cleaned copy without modifying the original.
    """

    # -----------------------------------------------------
    # Personal Information
    # -----------------------------------------------------

    personal = resume.personal_information

    cleaned_personal = personal.model_copy(
        update={
            "full_name": clean_name(personal.full_name),
            "email": clean_email(personal.email),
            "phone": clean_phone(personal.phone),
            "location": clean_text(personal.location),
            "linkedin": clean_text(personal.linkedin),
            "github": clean_text(personal.github),
            "portfolio": clean_text(personal.portfolio),
        }
    )

    # -----------------------------------------------------
    # Education
    # -----------------------------------------------------

    cleaned_education = []

    for education in resume.education:
        cleaned_education.append(
            education.model_copy(
                update={
                    "degree": clean_text(education.degree),
                    "institution": clean_text(education.institution),
                    "specialization": clean_text(
                        education.specialization
                    ),
                    "graduation_year": clean_text(
                        education.graduation_year
                    ),
                    "grade": clean_text(education.grade),
                }
            )
        )

    # -----------------------------------------------------
    # Work Experience
    # -----------------------------------------------------

    cleaned_experience = []

    for experience in resume.work_experience:
        cleaned_experience.append(
            experience.model_copy(
                update={
                    "company_name": clean_text(
                        experience.company_name
                    ),
                    "job_title": clean_text(
                        experience.job_title
                    ),
                    "employment_type": clean_text(
                        experience.employment_type
                    ),
                    "start_date": clean_text(
                        experience.start_date
                    ),
                    "end_date": clean_text(
                        experience.end_date
                    ),
                    "responsibilities": clean_text_list(
                        experience.responsibilities
                    ),
                    "achievements": clean_text_list(
                        experience.achievements
                    ),
                }
            )
        )

    # -----------------------------------------------------
    # Projects
    # -----------------------------------------------------

    cleaned_projects = []

    for project in resume.projects:
        cleaned_projects.append(
            project.model_copy(
                update={
                    "project_name": clean_text(
                        project.project_name
                    ),
                    "description": clean_text(
                        project.description
                    ),
                    "technologies": clean_skills(
                        project.technologies
                    ),
                    "role": clean_text(project.role),
                }
            )
        )

    # -----------------------------------------------------
    # Certifications
    # -----------------------------------------------------

    cleaned_certifications = []

    for certification in resume.certifications:
        cleaned_certifications.append(
            certification.model_copy(
                update={
                    "certification_name": clean_text(
                        certification.certification_name
                    ),
                    "issuing_organization": clean_text(
                        certification.issuing_organization
                    ),
                    "issue_date": clean_text(
                        certification.issue_date
                    ),
                    "credential_id": clean_text(
                        certification.credential_id
                    ),
                }
            )
        )

    # -----------------------------------------------------
    # Internships
    # -----------------------------------------------------

    cleaned_internships = []

    for internship in resume.internships:
        cleaned_internships.append(
            internship.model_copy(
                update={
                    "organization": clean_text(
                        internship.organization
                    ),
                    "role": clean_text(internship.role),
                    "duration": clean_text(internship.duration),
                    "responsibilities": clean_text_list(
                        internship.responsibilities
                    ),
                }
            )
        )

    # -----------------------------------------------------
    # Additional Sections
    # -----------------------------------------------------

    cleaned_additional_sections = []

    for section in resume.additional_sections:
        cleaned_additional_sections.append(
            section.model_copy(
                update={
                    "section_heading": (
                        clean_text(section.section_heading) or ""
                    ),
                    "content": (
                        clean_text(section.content) or ""
                    ),
                    "category": clean_text(section.category),
                }
            )
        )

    # -----------------------------------------------------
    # Return Cleaned Resume
    # -----------------------------------------------------

    return resume.model_copy(
        update={
            "personal_information": cleaned_personal,
            "professional_summary": clean_text(
                resume.professional_summary
            ),
            "professional_headline": clean_text(
                resume.professional_headline
            ),
            "skills": clean_skills(resume.skills),
            "work_experience": cleaned_experience,
            "education": cleaned_education,
            "projects": cleaned_projects,
            "certifications": cleaned_certifications,
            "internships": cleaned_internships,
            "achievements": clean_text_list(
                resume.achievements
            ),
            "languages": clean_text_list(
                resume.languages
            ),
            "additional_information": clean_dictionary(
                resume.additional_information
            ),
            "other_sections": clean_dictionary(
                resume.other_sections
            ),
            "additional_sections": cleaned_additional_sections,
        }
    )


# =========================================================
# 8. COMPLETE RESUME VALIDATION
# =========================================================

def validate_resume_data(resume: ResumeData) -> list[str]:
    """
    Report suspicious or invalid information.

    This function does not delete or modify resume data.
    """

    issues = []

    personal = resume.personal_information

    if personal.email and not validate_email(personal.email):
        issues.append("Email address has an invalid format.")

    if personal.phone and not validate_phone(personal.phone):
        issues.append("Phone number has an unusual length.")

    if (
        resume.total_experience_years is not None
        and resume.total_experience_years < 0
    ):
        issues.append("Total experience cannot be negative.")

    return issues
