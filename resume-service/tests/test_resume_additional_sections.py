
from app.services.resume_parser import parse_resume


def test_parse_resume_custom_sections():

    resume_text = """
    John Smith

    EDUCATION

    B.Tech in Computer Science
    ABC Engineering College

    PUBLICATIONS

    Research Paper: AI in Recruitment
    Published in International Journal of Technology.

    VOLUNTEER EXPERIENCE

    Volunteer at Community Learning Center.
    Helped students learn programming.

    HOBBIES AND INTERESTS

    Reading technical books.
    Playing chess.
    """

    result = parse_resume(resume_text)

    headings = [
        section.section_heading.lower()
        for section in result.additional_sections
    ]

    assert "publications" in headings
    assert "volunteer experience" in headings
    assert "hobbies and interests" in headings
