
from pydub import AudioSegment
from pydub.silence import detect_silence


class SilenceDetector:
    """Detect silent intervals in audio recordings."""

    def __init__(
        self,
        silence_threshold_db=-40,
        minimum_silence_duration=1000
    ):
        self.silence_threshold_db = silence_threshold_db
        self.minimum_silence_duration = minimum_silence_duration

    def detect(self, audio_path: str) -> list:
        audio = AudioSegment.from_file(audio_path)

        silent_ranges = detect_silence(
            audio,
            min_silence_len=self.minimum_silence_duration,
            silence_thresh=self.silence_threshold_db
        )

        return [
            {
                "start": start / 1000,
                "end": end / 1000,
                "duration": (end - start) / 1000
            }
            for start, end in silent_ranges
        ]

    def is_silent(self, audio_path: str) -> bool:
        audio = AudioSegment.from_file(audio_path)

        return audio.dBFS < self.silence_threshold_db
