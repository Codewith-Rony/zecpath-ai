
import pytest

from answer_understanding.intent_classifier import IntentClassifier


@pytest.fixture
def classifier():
    return IntentClassifier()


@pytest.mark.parametrize(
    "question, answer, expected",
    [
        (
            "What programming languages do you know?",
            "I know Python and Java.",
            "skills",
        ),
        (
            "How many years of experience do you have?",
            "I have two years of experience.",
            "experience",
        ),
        (
            "When can you join?",
            "I can join immediately.",
            "availability",
        ),
        (
            "What is your expected salary?",
            "I expect 4 LPA.",
            "salary_expectation",
        ),
        (
            "What is your highest qualification?",
            "I completed B.Tech.",
            "education",
        ),
        (
            "Tell me about yourself.",
            "I enjoy learning new technologies.",
            "general",
        ),
        (
            "",
            "I enjoy learning new technologies.",
            "general",
        ),
        (
            "What programming languages do you know?",
            "",
            "unknown",
        ),
    ],
)
def test_intent_classification(classifier, question, answer, expected):
    assert classifier.classify(question, answer) == expected
