
import pytest

from speech.normalizer import TranscriptNormalizer


@pytest.fixture
def normalizer():
    return TranscriptNormalizer()


def test_removes_filler_words(normalizer):
    result = normalizer.normalize(
        "um I worked with Python uh for two years"
    )
    assert result == "I worked with Python for two years."


def test_normalizes_whitespace(normalizer):
    result = normalizer.normalize(
        "  I   know   Python   "
    )
    assert result == "I know Python."


def test_adds_punctuation(normalizer):
    result = normalizer.normalize(
        "I am a software developer"
    )
    assert result.endswith(".")


def test_preserves_existing_punctuation(normalizer):
    result = normalizer.normalize(
        "Are you familiar with Django?"
    )
    assert result == "Are you familiar with Django?"


def test_empty_transcript(normalizer):
    assert normalizer.normalize("") == ""


def test_rejects_non_string_input(normalizer):
    with pytest.raises(TypeError):
        normalizer.normalize(None)


def test_does_not_remove_meaningful_like(normalizer):
    result = normalizer.normalize(
        "I like Python"
    )
    assert result == "I like Python."

