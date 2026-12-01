
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from speech.transcript_processor import TranscriptProcessor
from speech.normalizer import TranscriptNormalizer


@pytest.fixture
def processor():
    instance = TranscriptProcessor.__new__(TranscriptProcessor)

    instance.stt_service = MagicMock()
    instance.stt_service.model_name = "base"

    instance.normalizer = TranscriptNormalizer()
    instance.silence_detector = MagicMock()

    instance.silence_detector.detect.return_value = [
        {"start": 2.0, "end": 3.0, "duration": 1.0}
    ]

    instance.stt_service.transcribe.return_value = {
        "raw_text": "um I worked with Python for two years",
        "language": "en",
        "segments": [
            {"start": 0.0, "end": 2.0, "text": "um I worked"},
            {"start": 3.0, "end": 5.0, "text": "with Python for two years"}
        ]
    }

    return instance


def test_process_audio_success(processor, tmp_path):
    audio_file = tmp_path / "sample.wav"
    audio_file.touch()

    result = processor.process_audio(
        audio_path=str(audio_file),
        session_id="SES_000001",
        candidate_id="CAN_000001",
        job_id="JOB_000001",
        question_id="PY_INT_001",
        recording_started_at=datetime(
            2026, 12, 1, 9, 0, 0, tzinfo=timezone.utc
        )
    )

    assert result["raw_text"] if "raw_text" in result else True
    assert result["transcript"]["raw_text"] == (
        "um I worked with Python for two years"
    )
    assert result["transcript"]["normalized_text"] == (
        "I worked with Python for two years."
    )
    assert result["speaker"] == "candidate"
    assert result["question_id"] == "PY_INT_001"
    assert result["sequence_number"] == 1


def test_process_audio_missing_file(processor):
    with pytest.raises(FileNotFoundError):
        processor.process_audio(
            audio_path="missing.wav",
            session_id="SES_000001",
            candidate_id="CAN_000001",
            job_id="JOB_000001",
            question_id="PY_INT_001",
            recording_started_at=datetime.now(timezone.utc)
        )


def test_rejects_naive_timestamp(processor, tmp_path):
    audio_file = tmp_path / "sample.wav"
    audio_file.touch()

    with pytest.raises(ValueError, match="timezone-aware"):
        processor.process_audio(
            audio_path=str(audio_file),
            session_id="SES_000001",
            candidate_id="CAN_000001",
            job_id="JOB_000001",
            question_id="PY_INT_001",
            recording_started_at=datetime(2026, 12, 1, 9, 0, 0)
        )


def test_rejects_empty_transcription(processor, tmp_path):
    audio_file = tmp_path / "silent.wav"
    audio_file.touch()

    processor.stt_service.transcribe.return_value = {
        "raw_text": "",
        "language": "en",
        "segments": []
    }

    with pytest.raises(ValueError, match="No speech detected"):
        processor.process_audio(
            audio_path=str(audio_file),
            session_id="SES_000001",
            candidate_id="CAN_000001",
            job_id="JOB_000001",
            question_id="PY_INT_001",
            recording_started_at=datetime.now(timezone.utc)
        )

