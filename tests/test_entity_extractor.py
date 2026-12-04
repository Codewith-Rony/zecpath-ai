
import pytest

from answer_understanding.entity_extractor import EntityExtractor


@pytest.fixture
def extractor():
    return EntityExtractor()


def test_extract_skills(extractor):
    text = "I know Python, React and FastAPI."
    result = extractor.extract_skills(text)

    assert result == ["Python", "React", "FastAPI"]


def test_extract_experience(extractor):
    text = "I have 2 years of experience."
    result = extractor.extract_experience(text)

    assert result == ["2 years of experience"]


def test_extract_internship(extractor):
    text = "I completed a Python internship."
    result = extractor.extract_experience(text)

    assert result == ["internship"]


def test_extract_availability(extractor):
    text = "I can join immediately."
    result = extractor.extract_availability(text)

    assert result == "immediately"


def test_extract_notice_period(extractor):
    text = "I can join in 30 days."
    result = extractor.extract_availability(text)

    assert result == "30 days"


def test_extract_salary_lpa(extractor):
    text = "My expected salary is 4.5 LPA."
    result = extractor.extract_salary(text)

    assert result == "4.5 LPA"


def test_extract_salary_monthly(extractor):
    text = "My expected salary is 25000 per month."
    result = extractor.extract_salary(text)

    assert result == "25000 per month"


def test_empty_answer(extractor):
    result = extractor.extract("")

    assert result == {
        "skills": [],
        "experience": [],
        "availability": None,
        "salary_expectation": None
    }


def test_no_matching_entities(extractor):
    result = extractor.extract("I enjoy learning new things.")

    assert result == {
        "skills": [],
        "experience": [],
        "availability": None,
        "salary_expectation": None
    }
