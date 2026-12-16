
from app.schemas.resume import (
    ResumeData,
    PersonalInformation,
    Education
)


def test_resume_schema_creation():

    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="John Smith",
            email="john@example.com",
            phone="9876543210"
        ),
        professional_headline="Python Developer",
        skills=["Python", "FastAPI", "MySQL"],
        education=[
            Education(
                degree="B.Sc Computer Science",
                institution="ABC College",
                graduation_year="2025"
            )
        ]
    )

    assert resume.personal_information.full_name == "John Smith"
    assert "Python" in resume.skills
    assert len(resume.education) == 1


def test_empty_resume_schema():

    resume = ResumeData()

    assert resume.personal_information.full_name is None
    assert resume.skills == []
    assert resume.work_experience == []
    assert resume.education == []
    assert resume.projects == []
