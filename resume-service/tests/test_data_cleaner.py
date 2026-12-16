
from app.schemas.resume import (
    ResumeData,
    PersonalInformation,
    WorkExperience,
)

from app.services.data_cleaner import (
    clean_resume_data,
    validate_resume_data,
)


def test_clean_personal_information():

    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="  John Smith  ",
            email=" JOHN@EXAMPLE.COM ",
            phone="+91 98765 43210",
        )
    )

    result = clean_resume_data(resume)

    assert result.personal_information.full_name == "John Smith"
    assert result.personal_information.email == "john@example.com"
    assert result.personal_information.phone == "+91 98765 43210"


def test_clean_duplicate_skills():

    resume = ResumeData(
        skills=[
            "Python",
            " Python ",
            "FASTAPI",
            "FastAPI",
            "",
            "MySQL",
        ]
    )

    result = clean_resume_data(resume)

    assert result.skills == ["Python", "FASTAPI", "MySQL"]


def test_clean_work_experience():

    resume = ResumeData(
        work_experience=[
            WorkExperience(
                company_name="  ABC Technologies  ",
                job_title=" Python Developer ",
                responsibilities=[
                    " Developed APIs ",
                    "Developed APIs",
                    "",
                ],
            )
        ]
    )

    result = clean_resume_data(resume)

    experience = result.work_experience[0]

    assert experience.company_name == "ABC Technologies"
    assert experience.job_title == "Python Developer"
    assert experience.responsibilities == ["Developed APIs"]


def test_validate_invalid_email():

    resume = ResumeData(
        personal_information=PersonalInformation(
            email="invalid-email"
        )
    )

    issues = validate_resume_data(resume)

    assert "Email address has an invalid format." in issues


def test_validate_invalid_phone():

    resume = ResumeData(
        personal_information=PersonalInformation(
            phone="123"
        )
    )

    issues = validate_resume_data(resume)

    assert "Phone number has an unusual length." in issues


def test_original_resume_is_not_modified():

    resume = ResumeData(
        personal_information=PersonalInformation(
            full_name="  John Smith  "
        )
    )

    result = clean_resume_data(resume)

    assert resume.personal_information.full_name == "  John Smith  "
    assert result.personal_information.full_name == "John Smith"

def test_validate_negative_experience():

    resume = ResumeData(
        total_experience_years=-2
    )

    issues = validate_resume_data(resume)

    assert "Total experience cannot be negative." in issues


def test_validate_valid_resume():

    resume = ResumeData(
        personal_information=PersonalInformation(
            email="john@example.com",
            phone="+91 9876543210",
        ),
        total_experience_years=3,
    )

    issues = validate_resume_data(resume)

    assert issues == []
