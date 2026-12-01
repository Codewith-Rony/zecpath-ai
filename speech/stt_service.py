
import whisper
from pathlib import Path


class SpeechToTextService:
    """Local speech-to-text service using OpenAI Whisper."""

    def __init__(self, model_name="base"):
        self.model_name = model_name
        self.model = whisper.load_model(model_name)

    def transcribe(
    self,
    audio_path: str,
    language: str | None = None,
    initial_prompt: str | None = None
) -> dict:
        """Convert an audio file into text."""

        path = Path(audio_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        result = self.model.transcribe(
            str(path),
            language=language,
            initial_prompt=initial_prompt,
            fp16=False,
            verbose=False
        )

        return {
            "raw_text": result["text"].strip(),
            "language": result["language"],
            "segments": result["segments"]
        }
