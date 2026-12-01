
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from speech.stt_service import SpeechToTextService
from speech.normalizer import TranscriptNormalizer
from speech.silence_detector import SilenceDetector


class TranscriptProcessor:
    """Coordinates speech recognition and transcript processing."""

    def __init__(self, model_name="base"):
        self.stt_service = SpeechToTextService(model_name)
        self.normalizer = TranscriptNormalizer()
        self.silence_detector = SilenceDetector()

    def process_audio(
        self,
        audio_path: str,
        session_id: str,
        candidate_id: str,
        job_id: str,
        question_id: str | None,
        recording_started_at: datetime,
        speaker: str = "candidate",
        language: str | None = None,
        message_type: str = "answer",
        sequence_number: int = 1,
        is_partial: bool = False,
        initial_prompt: str | None = None,
    ) -> dict:
        """Convert audio into a structured transcript entry."""

        if not Path(audio_path).is_file():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        if recording_started_at.tzinfo is None:
            raise ValueError(
                "recording_started_at must be timezone-aware."
            )

        if speaker not in {"ai", "candidate"}:
            raise ValueError("Invalid speaker.")

        if sequence_number < 1:
            raise ValueError("sequence_number must be positive.")

        # Detect silence in the recording.
        silence_ranges = self.silence_detector.detect(audio_path)

        # Convert speech into text.
        stt_result = self.stt_service.transcribe(
    audio_path,
    language=language,
    initial_prompt=initial_prompt
)

        raw_text = stt_result["raw_text"]
        normalized_text = self.normalizer.normalize(raw_text)

        if not raw_text:
            raise ValueError(
                "No speech detected in the audio recording."
            )

        segments = stt_result.get("segments", [])

        # Calculate utterance timestamps from audio-relative offsets.
        if segments:
            start_offset = segments[0]["start"]
            end_offset = segments[-1]["end"]

            started_at = (
                recording_started_at
                + timedelta(seconds=start_offset)
            )
            ended_at = (
                recording_started_at
                + timedelta(seconds=end_offset)
            )

            started_at = started_at.astimezone(timezone.utc)
            ended_at = ended_at.astimezone(timezone.utc)

            started_at = started_at.isoformat(timespec="milliseconds")
            ended_at = ended_at.isoformat(timespec="milliseconds")
        else:
            started_at = None
            ended_at = None

        return {
            "transcript_id": f"TRN_{uuid4().hex[:12].upper()}",
            "session_id": session_id,
            "candidate_id": candidate_id,
            "job_id": job_id,
            "question_id": question_id,
            "speaker": speaker,
            "message_type": message_type,
            "transcript": {
                "raw_text": raw_text,
                "normalized_text": normalized_text,
                "language": stt_result["language"]
            },
            "timestamp": {
                "started_at": started_at,
                "ended_at": ended_at
            },
            "confidence": {
                "score": None,
                "source": "whisper",
                "model": self.stt_service.model_name
            },
            "sequence_number": sequence_number,
            "is_partial": is_partial,
            "silence_ranges": silence_ranges
        }
