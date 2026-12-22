
import re

from app.services.data_cleaner import clean_resume_data
from app.schemas.resume import (
    ResumeData,
    PersonalInformation,
    Education,
    WorkExperience,
    Project,
    Certification,
    Internship,
    AdditionalSection,
)


# =========================================================
# 1. SECTION HEADINGS
# =========================================================

SECTION_ALIASES = {
    "professional_summary": [
        "summary",
        "professional summary",
        "career summary",
        "profile",
        "professional profile",
        "about me",
        "objective",
        "career objective",
    ],
    "skills": [
        "skills",
        "technical skills",
        "core skills",
        "key skills",
        "technical expertise",
        "competencies",
    ],
    "work_experience": [
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "experience",
        "career history",
    ],
    "education": [
        "education",
        "academic background",
        "educational qualifications",
        "academic qualifications",
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "key projects",
        "project experience",
    ],
    "certifications": [
        "certification",
        "certifications",
        "professional certifications",
        "certificates",
        "courses",
        "professional development",
        "training",
        "licenses",
        "licences",
    ],
    "internships": [
        "internship",
        "internships",
        "internship experience",
        "internship details",
    ],
    "achievements": [
        "achievements",
        "accomplishments",
        "awards",
        "honors",
        "honours",
    ],
    "languages": [
        "languages",
        "language proficiency",
        "language skills",
    ],
}

ALL_HEADINGS = {
    heading
    for headings in SECTION_ALIASES.values()
    for heading in headings
}

HEADING_TO_CATEGORY = {
    heading: category
    for category, headings in SECTION_ALIASES.items()
    for heading in headings
}


# =========================================================
# 2. GENERAL HELPERS
# =========================================================

def clean_line(line: str) -> str:
    """Remove common bullet characters and surrounding spaces."""
    return re.sub(r"^[\sâ€¢â—â–ªâ—¦\-*]+", "", line).strip()


def normalize_heading(line: str) -> str:
    """Normalize a possible section heading."""
    heading = line.strip().lower()
    heading = heading.rstrip(":").strip()
    heading = re.sub(r"\s+", " ", heading)
    return heading


def is_section_heading(line: str) -> bool:
    """Check whether a line is a recognized section heading."""
    return normalize_heading(line) in ALL_HEADINGS


def split_sections(text: str) -> tuple[dict[str, list[str]], list[str]]:
    """
    Divide resume text into recognized sections.
    Unknown headings are also preserved as custom sections.
    """
    sections = {}
    custom_sections = []

    current_heading = None
    current_lines = []

    def save_current():
        nonlocal current_heading, current_lines

        if current_heading is None:
            return

        content = "\n".join(current_lines).strip()

        if not content:
            return

        if current_heading in HEADING_TO_CATEGORY:
            category = HEADING_TO_CATEGORY[current_heading]
            sections.setdefault(category, []).append(content)
        else:
            custom_sections.append(
                f"{current_heading}\n{content}"
            )

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line:
            if current_heading is not None:
                current_lines.append("")
            continue

        normalized = normalize_heading(line)

        if normalized in ALL_HEADINGS:
            save_current()
            current_heading = normalized
            current_lines = []
            continue

        possible_custom_heading = (
            len(line) <= 60
            and not line.endswith(".")
            and (
                line.endswith(":")
                or (
                    line.isupper()
                    and ":" not in line
                    and not re.search(r"\d", line)
                )
            )
        )

        if possible_custom_heading and current_heading is not None:
            save_current()
            current_heading = normalized
            current_lines = []
            continue

        if current_heading is not None:
            current_lines.append(line)

    save_current()

    return sections, custom_sections


def get_section_text(
    sections: dict[str, list[str]],
    category: str,
) -> str:
    """Combine all occurrences of a section."""
    return "\n\n".join(sections.get(category, []))


# =========================================================
# 3. PERSONAL INFORMATION
# =========================================================

def extract_candidate_name(text: str) -> str | None:
    """Find a likely candidate name near the beginning."""

    ignored_words = {
        "resume",
        "curriculum vitae",
        "cv",
        "profile",
    }

    for line in text.splitlines()[:8]:
        line = line.strip()

        if not line:
            continue

        if line.lower() in ignored_words:
            continue

        if "@" in line or "://" in line:
            continue

        if re.search(r"\d", line):
            continue

        if re.search(
            r"\b(developer|engineer|manager|designer|analyst|student)\b",
            line,
            re.IGNORECASE,
        ):
            continue

        words = line.split()

        if 2 <= len(words) <= 4:
            if all(
                re.fullmatch(r"[A-Za-z][A-Za-z'.-]*", word)
                for word in words
            ):
                return line

    return None


def extract_email(text: str) -> str | None:
    match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text,
    )
    return match.group(0) if match else None


def extract_phone(text: str) -> str | None:
    patterns = [
        r"(?:\+?\d{1,3}[\s.-]?)?"
        r"(?:\d{3,5}[\s.-]?)"
        r"\d{5,8}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)

        if match:
            phone = match.group(0).strip()

            if len(re.sub(r"\D", "", phone)) >= 10:
                return phone

    return None


def extract_linkedin(text: str) -> str | None:
    match = re.search(
        r"https?://(?:www\.)?linkedin\.com/[^\s,]+",
        text,
        re.IGNORECASE,
    )
    return match.group(0).rstrip(".,;") if match else None


def extract_github(text: str) -> str | None:
    match = re.search(
        r"https?://(?:www\.)?github\.com/[^\s,]+",
        text,
        re.IGNORECASE,
    )
    return match.group(0).rstrip(".,;") if match else None


def extract_portfolio(text: str) -> str | None:
    patterns = [
        r"(?:portfolio|personal website|website)\s*:\s*(https?://\S+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).rstrip(".,;")

    return None


def extract_location(text: str) -> str | None:
    patterns = [
        r"(?:location|address|based in)\s*:\s*([^\n]+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip()

    return None


# =========================================================
# 4. SKILLS
# =========================================================

SKILL_KEYWORDS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "C",
    "C++",
    "C#",
    "HTML",
    "CSS",
    "React",
    "Angular",
    "Vue",
    "FastAPI",
    "Django",
    "Flask",
    "Spring Boot",
    "Node.js",
    "Express",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "Redis",
    "SQL",
    "Docker",
    "Kubernetes",
    "Git",
    "GitHub",
    "AWS",
    "Azure",
    "Machine Learning",
    "Deep Learning",
    "Pandas",
    "NumPy",
    "Communication",
    "Leadership",
    "Problem Solving",
]


def extract_skills(text: str) -> list[str]:
    """Find skills from the configured keyword list."""
    found_skills = []

    for skill in SKILL_KEYWORDS:
        pattern = (
            r"(?<![A-Za-z0-9+#.])"
            + re.escape(skill)
            + r"(?![A-Za-z0-9+#.])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills


# =========================================================
# 5. EDUCATION
# =========================================================

DEGREE_KEYWORDS = [
    "Bachelor of Technology",
    "Bachelor of Engineering",
    "Bachelor of Science",
    "Bachelor of Commerce",
    "Bachelor of Arts",
    "Master of Technology",
    "Master of Engineering",
    "Master of Science",
    "Master of Commerce",
    "Master of Business Administration",
    "Doctor of Philosophy",
    "B.Tech",
    "B.E.",
    "B.Sc",
    "B.Com",
    "B.A.",
    "M.Tech",
    "M.E.",
    "M.Sc",
    "M.Com",
    "MBA",
    "Ph.D",
    "Bachelor",
    "Master",
    "Diploma",
]


def extract_education(text: str) -> list[Education]:
    education_list = []

    metadata_pattern = re.compile(
        r"^(?:graduation\s+year|year|passing\s+year|"
        r"cgpa|gpa|percentage|grade)\s*:",
        re.IGNORECASE,
    )

    for block in re.split(r"\n\s*\n", text):
        lines = [
            clean_line(line)
            for line in block.splitlines()
            if line.strip()
        ]

        if not lines:
            continue

        degree = None
        institution = None
        specialization = None
        graduation_year = None
        grade = None
        degree_line_index = None

        # First scan every line for year and grade.
        for line in lines:
            year_match = re.search(
                r"(?:graduation\s+year|passing\s+year|year)\s*:\s*((?:19|20)\d{2})",
                line,
                re.IGNORECASE,
            )

            if not year_match:
                year_match = re.search(
                    r"\b(?:19|20)\d{2}\b",
                    line,
                )

            if year_match:
                graduation_year = year_match.group(
                    1
                ) if year_match.lastindex else year_match.group(0)

            grade_match = re.search(
                r"(?:CGPA|GPA|Percentage|Grade)\s*:\s*([0-9.]+%?)",
                line,
                re.IGNORECASE,
            )

            if grade_match:
                grade = grade_match.group(1)

        # Find degree and specialization.
        for index, line in enumerate(lines):
            parts = re.split(
                r"\s+[â€”â€“-]\s+|\s+\|\s+",
                line,
                maxsplit=1,
            )

            degree_part = parts[0].strip()

            for keyword in sorted(
                DEGREE_KEYWORDS,
                key=len,
                reverse=True,
            ):
                if re.search(
                    re.escape(keyword),
                    degree_part,
                    re.IGNORECASE,
                ):
                    degree_line_index = index

                    if re.search(
                        r"\s+in\s+",
                        degree_part,
                        re.IGNORECASE,
                    ):
                        degree, specialization = re.split(
                            r"\s+in\s+",
                            degree_part,
                            maxsplit=1,
                            flags=re.IGNORECASE,
                        )

                        degree = degree.strip()
                        specialization = specialization.strip()
                    else:
                        degree = degree_part

                    if len(parts) > 1:
                        institution = parts[1].strip()

                    break

            if degree:
                break

        # Find institution from the next meaningful line.
        if degree and not institution and degree_line_index is not None:
            for next_line in lines[degree_line_index + 1:]:
                next_line = next_line.strip()

                if not next_line:
                    continue

                if metadata_pattern.match(next_line):
                    continue

                if re.search(r"\b(?:19|20)\d{2}\b", next_line):
                    continue

                institution = next_line.strip(" ,|-")
                break

        if institution:
            institution = re.sub(
                r"\b(?:19|20)\d{2}\b",
                "",
                institution,
            ).strip(" ,|-")

        if degree:
            education_list.append(
                Education(
                    degree=degree,
                    institution=institution or None,
                    specialization=specialization,
                    graduation_year=graduation_year,
                    grade=grade,
                )
            )

    return education_list


    metadata_pattern = re.compile(
        r"^(?:graduation\s+year|year|passing\s+year|"
        r"cgpa|gpa|percentage|grade)\s*:",
        re.IGNORECASE,
    )

    for block in re.split(r"\n\s*\n", text):
        lines = [
            clean_line(line)
            for line in block.splitlines()
            if line.strip()
        ]

        if not lines:
            continue

        degree = None
        institution = None
        specialization = None
        graduation_year = None
        grade = None

        degree_line_index = None

        for index, line in enumerate(lines):
            year_match = re.search(
                r"\b(?:19|20)\d{2}\b",
                line,
            )

            if year_match:
                graduation_year = year_match.group(0)

            grade_match = re.search(
                r"(?:CGPA|GPA|Percentage|Grade)\s*:\s*([0-9.]+%?)",
                line,
                re.IGNORECASE,
            )

            if grade_match:
                grade = grade_match.group(1)

            parts = re.split(
                r"\s+[â€”â€“-]\s+|\s+\|\s+",
                line,
                maxsplit=1,
            )

            degree_part = parts[0].strip()

            for keyword in sorted(
                DEGREE_KEYWORDS,
                key=len,
                reverse=True,
            ):
                if re.search(
                    re.escape(keyword),
                    degree_part,
                    re.IGNORECASE,
                ):
                    degree_line_index = index

                    if re.search(
                        r"\s+in\s+",
                        degree_part,
                        re.IGNORECASE,
                    ):
                        degree, specialization = re.split(
                            r"\s+in\s+",
                            degree_part,
                            maxsplit=1,
                            flags=re.IGNORECASE,
                        )

                        degree = degree.strip()
                        specialization = specialization.strip()
                    else:
                        degree = degree_part

                    if len(parts) > 1:
                        institution = parts[1].strip()

                    break

            if degree:
                break

        # If institution is not on the degree line,
        # look for the next meaningful line.
        if degree and not institution and degree_line_index is not None:
            for next_line in lines[degree_line_index + 1:]:
                next_line = next_line.strip()

                if not next_line:
                    continue

                if metadata_pattern.match(next_line):
                    continue

                if re.search(r"\b(?:19|20)\d{2}\b", next_line):
                    continue

                institution = next_line.strip(" ,|-")
                break

        if institution:
            institution = re.sub(
                r"\b(?:19|20)\d{2}\b",
                "",
                institution,
            ).strip(" ,|-")

        if degree:
            education_list.append(
                Education(
                    degree=degree,
                    institution=institution or None,
                    specialization=specialization,
                    graduation_year=graduation_year,
                    grade=grade,
                )
            )

    return education_list


# =========================================================
# 6. WORK EXPERIENCE
# =========================================================

DATE_RANGE_PATTERN = re.compile(
    r"("
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}|\d{4}"
    r")\s*(?:-|â€“|â€”|\bto\b)\s*("
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}|\d{4}|Present|Current"
    r")",
    re.IGNORECASE,
)

def extract_work_experience(text: str) -> list[WorkExperience]:
    experiences = []

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    current = None

    for index, line in enumerate(lines):
        date_match = DATE_RANGE_PATTERN.search(line)

        if date_match:
            job_title = None
            company = None

            # Check whether title and company are on one line.
            if index >= 1:
                previous_line = clean_line(lines[index - 1])

                parts = re.split(
                    r"\s+[â€”â€“-]\s+|\s+\|\s+",
                    previous_line,
                    maxsplit=1,
                )

                if len(parts) == 2:
                    job_title = parts[0].strip()
                    company = parts[1].strip()

                # Otherwise, check whether they are on separate lines.
                elif index >= 2:
                    job_title = clean_line(lines[index - 2])
                    company = clean_line(lines[index - 1])

            current = WorkExperience(
                job_title=job_title,
                company_name=company,
                start_date=date_match.group(1),
                end_date=date_match.group(2),
            )

            experiences.append(current)
            continue

        # Extract responsibilities belonging to the current job.
        if current is not None and re.match(
            r"^\s*[â€¢â—â–ªâ—¦\-*]\s*",
            line,
        ):
            responsibility = clean_line(line)

            if responsibility:
                current.responsibilities.append(responsibility)

    return experiences


# =========================================================
# 7. PROJECTS
# =========================================================

def extract_projects(text: str) -> list[Project]:
    projects = []

    for block in re.split(r"\n\s*\n", text):
        lines = [
            clean_line(line)
            for line in block.splitlines()
            if line.strip()
        ]

        if not lines:
            continue

        project_name = None
        description = None
        technologies = []
        role = None

        for line in lines:
            lower_line = line.lower()

            if lower_line.startswith("technologies:"):
                value = line.split(":", 1)[1]
                technologies = [
                    item.strip()
                    for item in re.split(r"[,;|]", value)
                    if item.strip()
                ]

            elif lower_line.startswith("role:"):
                role = line.split(":", 1)[1].strip()

            elif lower_line.startswith("description:"):
                description = line.split(":", 1)[1].strip()

            elif project_name is None:
                project_name = line

            elif description is None:
                description = line

        if project_name:
            projects.append(
                Project(
                    project_name=project_name,
                    description=description,
                    technologies=technologies,
                    role=role,
                )
            )

    return projects


# =========================================================
# 8. CERTIFICATIONS
# =========================================================

def extract_certifications(text: str) -> list[Certification]:
    certifications = []

    for block in re.split(r"\n\s*\n", text):
        lines = [
            clean_line(line)
            for line in block.splitlines()
            if line.strip()
        ]

        if not lines:
            continue

        name = None
        organization = None
        issue_date = None
        credential_id = None

        for line in lines:
            lower_line = line.lower()

            if lower_line.startswith(
                ("issuing organization:", "organization:", "issued by:")
            ):
                organization = line.split(":", 1)[1].strip()

            elif lower_line.startswith(
                ("issue date:", "date:", "issued:")
            ):
                issue_date = line.split(":", 1)[1].strip()

            elif lower_line.startswith(
                ("credential id:", "certificate id:", "credential:")
            ):
                credential_id = line.split(":", 1)[1].strip()

            elif name is None:
                name = line

        if name:
            certifications.append(
                Certification(
                    certification_name=name,
                    issuing_organization=organization,
                    issue_date=issue_date,
                    credential_id=credential_id,
                )
            )

    return certifications


# =========================================================
# 9. INTERNSHIPS
# =========================================================

def extract_internships(text: str) -> list[Internship]:
    internships = []
    current = None

    if not text or not text.strip():
        return internships

    def new_internship():
        return {
            "organization": None,
            "role": None,
            "duration": None,
            "responsibilities": [],
        }

    def save_current():
        nonlocal current

        if not current:
            return

        if current["organization"] or current["role"]:
            internships.append(
                Internship(
                    organization=current["organization"],
                    role=current["role"],
                    duration=current["duration"],
                    responsibilities=current["responsibilities"],
                )
            )

        current = None

    def add_responsibility(line):
        if current and len(line) > 5:
            if line not in current["responsibilities"]:
                current["responsibilities"].append(line)

    def is_noise(line):
        if "|" in line:
            return True

        if re.search(r"\b(?:PO|PSO)\s*\d+\b", line, re.I):
            return True

        if "(R2022)" in line.upper():
            return True

        if "name of the topic" in line.lower():
            return True

        return False

    for raw_line in text.splitlines():
        original = raw_line.strip()

        if not original or is_noise(original):
            continue

        is_bullet = bool(
            re.match(r"^[\sâ€¢â—â–ªâ—¦*-]+", original)
        )

        line = clean_line(original)
        lower = line.lower()

        if not line:
            continue

        if lower in (
            "internship",
            "internships",
            "internship experience",
        ):
            continue

        # Detect headings such as:
        # Software Engineering Intern â€” BluePeak Technologies
        # Krish Tec â€” Gen AI Intern
        heading_parts = re.split(
            r"\s+[â€”â€“-]\s+",
            line,
            maxsplit=1,
        )

        if len(heading_parts) == 2 and re.search(
            r"\bintern\b|\binternship\b",
            line,
            re.IGNORECASE,
        ):
            save_current()
            current = new_internship()

            first = heading_parts[0].strip()
            second = heading_parts[1].strip()

            if re.search(
                r"\bintern\b|\binternship\b",
                first,
                re.IGNORECASE,
            ):
                current["role"] = first
                current["organization"] = second

            else:
                current["organization"] = first
                current["role"] = second

            continue

        # Handle headings such as "Internship on Python"
        title_match = re.match(
            r"^internship\s+on\s+(.+)$",
            line,
            re.IGNORECASE,
        )

        if title_match:
            save_current()
            current = new_internship()
            current["role"] = (
                title_match.group(1).strip() + " Intern"
            )
            continue

        # Organization field
        organization_match = re.match(
            r"^(?:organization|company|employer)\s*:\s*(.+)$",
            line,
            re.IGNORECASE,
        )

        if organization_match:
            if current is None:
                current = new_internship()

            current["organization"] = (
                organization_match.group(1).strip()
            )
            continue

        # Role field
        role_match = re.match(
            r"^(?:role|position|designation|job title)\s*:\s*(.+)$",
            line,
            re.IGNORECASE,
        )

        if role_match:
            if current is None:
                current = new_internship()

            current["role"] = role_match.group(1).strip()
            continue

        # Duration field
        duration_match = re.match(
            r"^(?:duration|period)\s*:\s*(.+)$",
            line,
            re.IGNORECASE,
        )

        if duration_match:
            if current is None:
                current = new_internship()

            current["duration"] = (
                duration_match.group(1).strip()
            )
            continue

        if current is None:
            continue

        # Extract internship duration.
        date_match = DATE_RANGE_PATTERN.search(line)

        if not date_match:
            date_match = re.search(
                r"\b(?:\d{1,2}[/-])?\d{1,2}[/-]\d{4}"
                r"\s*(?:to|[-â€“â€”])\s*"
                r"(?:\d{1,2}[/-])?\d{1,2}[/-]\d{4}\b"
                r"|\b(?:19|20)\d{2}\s*[-â€“â€”]\s*"
                r"(?:19|20)\d{2}\b",
                line,
                re.IGNORECASE,
            )

        if date_match and current["duration"] is None:
            current["duration"] = date_match.group(0)
            continue

        # Handle descriptions such as:
        # Completed a Python internship at ABC Technologies.
        completed_match = re.search(
            r"(?:completed|pursued|undertook)\s+"
            r"(?:a|an)\s+(.+?)\s+internship\s+at\s+(.+?)"
            r"(?:,\s*|\.|$)",
            line,
            re.IGNORECASE,
        )

        if completed_match:
            current["role"] = (
                completed_match.group(1).strip() + " Intern"
            )
            current["organization"] = (
                completed_match.group(2).strip(" .,")
            )
            add_responsibility(line)
            continue

        # Handle descriptions such as:
        # Worked as a Software Intern at ABC Technologies.
        worked_match = re.search(
            r"worked as an?\s+(.+?)\s+at\s+(.+?)(?:,|\.|$)",
            line,
            re.IGNORECASE,
        )

        if worked_match:
            current["role"] = worked_match.group(1).strip()
            current["organization"] = (
                worked_match.group(2).strip(" .,")
            )
            add_responsibility(line)
            continue

        # Extract organization from descriptive text.
        organization_match = re.search(
            r"\binternship at\s+(.+?)"
            r"(?:,|\s+gaining|\s+where|\.|$)",
            line,
            re.IGNORECASE,
        )

        if organization_match and not current["organization"]:
            current["organization"] = (
                organization_match.group(1).strip(" .,-")
            )

        # Collect responsibilities.
        add_responsibility(line)

    save_current()

    # Remove duplicate internship records.
    unique_internships = []
    seen = set()

    for internship in internships:
        key = (
            (internship.organization or "").lower().strip(),
            (internship.role or "").lower().strip(),
            (internship.duration or "").lower().strip(),
        )

        if key not in seen:
            seen.add(key)
            unique_internships.append(internship)

    return unique_internships


# =========================================================
# 10. ACHIEVEMENTS AND LANGUAGES
# =========================================================

def extract_list_items(text: str) -> list[str]:
    items = []

    for line in text.splitlines():
        cleaned = clean_line(line)

        if cleaned:
            items.append(cleaned)

    return items


# =========================================================
# 11. MAIN RESUME PARSER
# =========================================================

def parse_resume(text: str) -> ResumeData:
    """
    Parse extracted resume text into structured ResumeData.

    Missing information remains None or an empty list.
    Unknown sections are preserved as AdditionalSection objects.
    """

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string")

    if not text.strip():
        return ResumeData()

    sections, custom_sections = split_sections(text)

    personal_information = PersonalInformation(
        full_name=extract_candidate_name(text),
        email=extract_email(text),
        phone=extract_phone(text),
        location=extract_location(text),
        linkedin=extract_linkedin(text),
        github=extract_github(text),
        portfolio=extract_portfolio(text),
    )

    summary_text = get_section_text(
        sections,
        "professional_summary",
    )

    skills_text = get_section_text(
        sections,
        "skills",
    )

    education_text = get_section_text(
        sections,
        "education",
    )

    experience_text = get_section_text(
        sections,
        "work_experience",
    )

    projects_text = get_section_text(
        sections,
        "projects",
    )

    certifications_text = get_section_text(
        sections,
        "certifications",
    )

    internships_text = get_section_text(
        sections,
        "internships",
    )

    achievements_text = get_section_text(
        sections,
        "achievements",
    )

    languages_text = get_section_text(
        sections,
        "languages",
    )

    skills = extract_skills(
        skills_text or text
    )

    education = extract_education(education_text)

    work_experience = extract_work_experience(
        experience_text
    )

    projects = extract_projects(projects_text)

    certifications = extract_certifications(
        certifications_text
    )

    internships = extract_internships(
        internships_text
    )

    achievements = extract_list_items(
        achievements_text
    )

    languages = extract_list_items(
        languages_text
    )

    additional_sections = []

    for custom_section in custom_sections:
        lines = custom_section.splitlines()

        if not lines:
            continue

        heading = lines[0].strip()
        content = "\n".join(lines[1:]).strip()

        if content:
            additional_sections.append(
                AdditionalSection(
                    section_heading=heading,
                    content=content,
                    category=None,
                )
            )

    resume_data = ResumeData(
        personal_information=personal_information,
        professional_summary=summary_text or None,
        skills=skills,
        education=education,
        work_experience=work_experience,
        projects=projects,
        certifications=certifications,
        internships=internships,
        achievements=achievements,
        languages=languages,
        additional_sections=additional_sections,
    )

    return clean_resume_data(resume_data)
