
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from speech.stt_service import SpeechToTextService


def test_audio_file_not_found():
    service = SpeechToTextService.__new__(
        SpeechToTextService
    )

    with pytest.raises(FileNotFoundError):
        service.transcribe("missing_audio.wav")


def test_transcribe_audio():
    service = SpeechToTextService.__new__(
        SpeechToTextService
    )

    service.model = MagicMock()
    service.model.transcribe.return_value = {
        "text": " Hello, I am a Python developer. ",
        "language": "en",
        "segments": [
            {
                "start": 0.0,
                "end": 2.5,
                "text": " Hello, I am a Python developer."
            }
        ]
    }

    with patch.object(Path, "exists", return_value=True):
        result = service.transcribe("sample.wav")

    assert result["raw_text"] == "Hello, I am a Python developer."
    assert result["language"] == "en"
    assert len(result["segments"]) == 1
