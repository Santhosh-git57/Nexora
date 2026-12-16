
from typing import Optional
from pydantic import BaseModel, Field


class PersonalInformation(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class WorkExperience(BaseModel):
    company_name: Optional[str] = None
    job_title: Optional[str] = None
    employment_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    specialization: Optional[str] = None
    graduation_year: Optional[str] = None
    grade: Optional[str] = None


class Project(BaseModel):
    project_name: Optional[str] = None
    description: Optional[str] = None
    technologies: list[str] = Field(default_factory=list)
    role: Optional[str] = None


class Certification(BaseModel):
    certification_name: Optional[str] = None
    issuing_organization: Optional[str] = None
    issue_date: Optional[str] = None
    credential_id: Optional[str] = None


class Internship(BaseModel):
    organization: Optional[str] = None
    role: Optional[str] = None
    duration: Optional[str] = None
    responsibilities: list[str] = Field(default_factory=list)


class AdditionalSection(BaseModel):
    section_heading: str
    content: str
    category: Optional[str] = None


class ResumeData(BaseModel):
    personal_information: PersonalInformation = Field(
        default_factory=PersonalInformation
    )

    professional_summary: Optional[str] = None
    professional_headline: Optional[str] = None
    total_experience_years: Optional[float] = None

    skills: list[str] = Field(default_factory=list)
    work_experience: list[WorkExperience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    internships: list[Internship] = Field(default_factory=list)

    achievements: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)

    additional_information: dict = Field(default_factory=dict)

    # Backward-compatible storage for existing parser output
    other_sections: dict[str, str] = Field(default_factory=dict)

    # Flexible storage for additional and previously unknown sections
    additional_sections: list[AdditionalSection] = Field(
        default_factory=list
    )
