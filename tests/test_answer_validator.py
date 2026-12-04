
import pytest

from answer_understanding.answer_validator import AnswerValidator


@pytest.fixture
def validator():
    return AnswerValidator()


def test_empty_answer(validator):
    result = validator.validate(
        "What skills do you know?",
        "",
        "skills",
        {}
    )

    assert result["answer_status"] == "empty"


def test_valid_skills_answer(validator):
    result = validator.validate(
        "What skills do you know?",
        "I know Python and React.",
        "skills",
        {"skills": ["Python", "React"]}
    )

    assert result["answer_status"] == "valid"


def test_vague_answer(validator):
    result = validator.validate(
        "What skills do you know?",
        "Some technologies",
        "skills",
        {"skills": []}
    )

    assert result["answer_status"] == "vague"


def test_missing_skills(validator):
    result = validator.validate(
        "What skills do you know?",
        "I enjoy learning new things.",
        "skills",
        {"skills": []}
    )

    assert result["answer_status"] == "incomplete"


def test_off_topic_answer(validator):
    result = validator.validate(
        "What skills do you know?",
        "Yesterday I watched a movie.",
        "skills",
        {"skills": []}
    )

    assert result["is_off_topic"] is True


def test_valid_salary_answer(validator):
    result = validator.validate(
        "What is your expected salary?",
        "I expect 4.5 LPA.",
        "salary_expectation",
        {"salary_expectation": "4.5 LPA"}
    )

    assert result["answer_status"] == "valid"


def test_missing_availability(validator):
    result = validator.validate(
        "When can you join?",
        "I am currently working on a project.",
        "availability",
        {"availability": None}
    )

    assert result["answer_status"] == "incomplete"
