
from app.services.resume_parser import parse_resume


def test_parse_resume_contact_information():

    resume_text = """
    John Smith
    Python Developer

    Email: john@example.com
    Phone: +91 9876543210

    LinkedIn: https://www.linkedin.com/in/johnsmith
    GitHub: https://github.com/johnsmith

    Skills: Python, FastAPI, MySQL
    """

    result = parse_resume(resume_text)

    assert result.personal_information.email == "john@example.com"
    assert result.personal_information.phone == "+91 9876543210"
    assert result.personal_information.linkedin == "https://www.linkedin.com/in/johnsmith"
    assert result.personal_information.github == "https://github.com/johnsmith"


def test_parse_resume_with_missing_information():

    resume_text = """
    John Smith
    Python Developer
    """

    result = parse_resume(resume_text)

    assert result.personal_information.email is None
    assert result.personal_information.phone is None
    assert result.personal_information.linkedin is None
    assert result.personal_information.github is None

def test_parse_resume_skills():

    resume_text = """
    John Smith

    Skills:
    Python, FastAPI, MySQL, React, Docker
    """

    result = parse_resume(resume_text)

    assert "Python" in result.skills
    assert "FastAPI" in result.skills
    assert "MySQL" in result.skills
    assert "React" in result.skills
    assert "Docker" in result.skills

def test_parse_resume_candidate_name():

    resume_text = """
    John Smith
    Python Developer

    Email: john@example.com
    Skills: Python, FastAPI
    """

    result = parse_resume(resume_text)

    assert result.personal_information.full_name == "John Smith"

def test_parse_resume_education():

    resume_text = """
    EDUCATION

    B.Tech in Computer Science
    ABC Engineering College
    Graduation Year: 2025
    CGPA: 8.5
    """

    result = parse_resume(resume_text)

    assert len(result.education) == 1

    education = result.education[0]

    assert education.degree == "B.Tech"
    assert education.institution == "ABC Engineering College"
    assert education.specialization == "Computer Science"
    assert education.graduation_year == "2025"
    assert education.grade == "8.5"

def test_extract_single_work_experience():
    from app.services.resume_parser import parse_resume

    text = """
    WORK EXPERIENCE

    Python Developer
    ABC Technologies
    January 2023 - December 2024

    - Developed REST APIs using FastAPI.
    - Worked with MySQL databases.
    """

    result = parse_resume(text)

    assert len(result.work_experience) == 1

    experience = result.work_experience[0]

    assert experience.job_title == "Python Developer"
    assert experience.company_name == "ABC Technologies"
    assert experience.start_date == "January 2023"
    assert experience.end_date == "December 2024"
    assert len(experience.responsibilities) == 2


def test_extract_multiple_work_experiences():
    from app.services.resume_parser import parse_resume

    text = """
    WORK EXPERIENCE

    Python Developer
    ABC Technologies
    January 2023 - December 2024

    - Developed REST APIs.

    Software Engineer
    XYZ Solutions
    January 2021 - December 2022

    - Built backend applications.
    """

    result = parse_resume(text)

    assert len(result.work_experience) == 2

    assert result.work_experience[0].company_name == "ABC Technologies"
    assert result.work_experience[1].company_name == "XYZ Solutions"


def test_extract_work_experience_dates():
    from app.services.resume_parser import parse_resume

    text = """
    EXPERIENCE

    Software Engineer
    ABC Technologies
    2022 - Present

    - Developed applications.
    """

    result = parse_resume(text)

    experience = result.work_experience[0]

    assert experience.start_date == "2022"
    assert experience.end_date == "Present"


def test_extract_work_experience_responsibilities():
    from app.services.resume_parser import parse_resume

    text = """
    WORK EXPERIENCE

    Backend Developer
    ABC Technologies
    January 2023 - December 2024

    - Developed REST APIs.
    - Managed database operations.
    - Improved application performance.
    """

    result = parse_resume(text)

    responsibilities = result.work_experience[0].responsibilities

    assert len(responsibilities) == 3
    assert "Developed REST APIs." in responsibilities
    assert "Managed database operations." in responsibilities


def test_parse_resume_without_work_experience():
    from app.services.resume_parser import parse_resume

    text = """
    John Smith
    john@example.com

    EDUCATION
    B.Tech in Computer Science
    ABC College
    """

    result = parse_resume(text)

    assert result.work_experience == []

def test_extract_single_project():
    from app.services.resume_parser import parse_resume

    text = """
    PROJECTS

    Online Job Portal
    Developed a job portal using React and FastAPI.
    Technologies: Python, React, MySQL
    Role: Backend Developer
    """

    result = parse_resume(text)

    assert len(result.projects) == 1

    project = result.projects[0]

    assert project.project_name == "Online Job Portal"
    assert project.description == "Developed a job portal using React and FastAPI."
    assert project.technologies == ["Python", "React", "MySQL"]
    assert project.role == "Backend Developer"


def test_extract_multiple_projects():
    from app.services.resume_parser import parse_resume

    text = """
    PROJECTS

    Online Job Portal
    Developed a job portal.
    Technologies: Python, React
    Role: Backend Developer

    Student Management System
    Developed a student management application.
    Technologies: Java, MySQL
    Role: Developer
    """

    result = parse_resume(text)

    assert len(result.projects) == 2
    assert result.projects[0].project_name == "Online Job Portal"
    assert result.projects[1].project_name == "Student Management System"


def test_extract_project_description():
    from app.services.resume_parser import parse_resume

    text = """
    PROJECTS

    Resume Analyzer
    Description: Built an application to analyze resumes.
    Role: Python Developer
    """

    result = parse_resume(text)

    project = result.projects[0]

    assert project.description == "Built an application to analyze resumes."


def test_parse_resume_without_projects():
    from app.services.resume_parser import parse_resume

    text = """
    John Smith
    john@example.com

    EDUCATION
    B.Tech in Computer Science
    ABC College
    """

    result = parse_resume(text)

    assert result.projects == []
