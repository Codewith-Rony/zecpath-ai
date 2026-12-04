
import pytest

from answer_understanding.understanding_engine import UnderstandingEngine


@pytest.fixture
def engine():
    return UnderstandingEngine()


def test_valid_skills_answer(engine):
    result = engine.understand(
        question="What programming languages do you know?",
        answer="I know Python, JavaScript and React.",
        question_id="Q001"
    )

    assert result["intent"] == "skills"
    assert result["entities"]["skills"] == [
        "Python", "JavaScript", "React"
    ]
    assert result["answer_status"] == "valid"
    assert result["is_off_topic"] is False


def test_salary_answer(engine):
    result = engine.understand(
        question="What is your expected salary?",
        answer="I expect 4.5 LPA.",
        question_id="Q002"
    )

    assert result["intent"] == "salary_expectation"
    assert result["entities"]["salary_expectation"] == "4.5 LPA"
    assert result["answer_status"] == "valid"


def test_empty_answer(engine):
    result = engine.understand(
        question="What skills do you know?",
        answer="",
        question_id="Q003"
    )

    assert result["intent"] == "unknown"
    assert result["answer_status"] == "empty"


def test_off_topic_answer(engine):
    result = engine.understand(
        question="What skills do you know?",
        answer="Yesterday I watched a movie.",
        question_id="Q004"
    )

    assert result["is_off_topic"] is True
    assert result["answer_status"] == "incomplete"


def test_original_answer_preserved(engine):
    answer = "I have 2 years of experience with Python."

    result = engine.understand(
        question="Tell me about your experience.",
        answer=answer,
        question_id="Q005"
    )

    assert result["original_answer"] == answer


def test_answer_id_generated(engine):
    result = engine.understand(
        question="What skills do you know?",
        answer="I know Python.",
        question_id="Q006"
    )

    assert result["answer_id"]
    assert result["question_id"] == "Q006"
