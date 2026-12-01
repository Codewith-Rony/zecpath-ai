
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[1]

SCHEMAS_DIR = ROOT / "schemas"
EXAMPLES_DIR = ROOT / "data" / "examples"
SCREENING_DATASET = (
    ROOT / "data" / "hr_screening" / "screening_questions.json"
)


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def validate_json_schema(schema_path, data):
    schema = load_json(schema_path)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

    errors = list(validator.iter_errors(data))

    assert not errors, "\n".join(
        f"{error.json_path}: {error.message}"
        for error in errors
    )


def test_voice_transcript_entries_match_schema():
    schema_path = SCHEMAS_DIR / "voice_transcript.schema.json"
    example = load_json(
        EXAMPLES_DIR / "voice_transcript_example.json"
    )

    assert "entries" in example
    assert len(example["entries"]) > 0

    for entry in example["entries"]:
        validate_json_schema(schema_path, entry)


def test_ai_screening_session_matches_schema():
    schema_path = SCHEMAS_DIR / "ai_screening_data.schema.json"
    example = load_json(
        EXAMPLES_DIR / "ai_screening_session_example.json"
    )

    validate_json_schema(schema_path, example)


def test_transcript_ids_are_unique():
    example = load_json(
        EXAMPLES_DIR / "voice_transcript_example.json"
    )

    transcript_ids = [
        entry["transcript_id"]
        for entry in example["entries"]
    ]

    assert len(transcript_ids) == len(set(transcript_ids))


def test_screening_references_existing_transcripts():
    transcript_example = load_json(
        EXAMPLES_DIR / "voice_transcript_example.json"
    )
    session = load_json(
        EXAMPLES_DIR / "ai_screening_session_example.json"
    )

    transcript_map = {
        entry["transcript_id"]: entry
        for entry in transcript_example["entries"]
    }

    session_transcript_ids = set(session["transcript_entry_ids"])

    assert session_transcript_ids == set(transcript_map)

    for interaction in session["question_interactions"]:
        for transcript_id in interaction["transcript_ids"]:
            assert transcript_id in session_transcript_ids

            transcript = transcript_map[transcript_id]

            assert transcript["session_id"] == session["session_id"]
            assert transcript["candidate_id"] == session["candidate_id"]
            assert transcript["job_id"] == session["job_id"]

            if transcript["question_id"] is not None:
                assert (
                    transcript["question_id"]
                    == interaction["question_id"]
                )


def test_question_ids_exist_in_day22_question_bank():
    dataset = load_json(SCREENING_DATASET)
    session = load_json(
        EXAMPLES_DIR / "ai_screening_session_example.json"
    )

    valid_question_ids = {
        question["question_id"]
        for question in dataset["questions"]
    }

    for interaction in session["question_interactions"]:
        assert interaction["question_id"] in valid_question_ids, (
            f"Unknown question ID: {interaction['question_id']}"
        )


def test_transcript_sequence_numbers_are_unique():
    example = load_json(
        EXAMPLES_DIR / "voice_transcript_example.json"
    )

    sequence_numbers = [
        entry["sequence_number"]
        for entry in example["entries"]
    ]

    assert len(sequence_numbers) == len(set(sequence_numbers))
