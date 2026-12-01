
from pydub import AudioSegment
from pydub.generators import Sine

from speech.silence_detector import SilenceDetector


def test_detect_silence(tmp_path):
    audio = AudioSegment.silent(duration=3000)

    audio_path = tmp_path / "silent.wav"
    audio.export(audio_path, format="wav")

    detector = SilenceDetector()

    result = detector.detect(str(audio_path))

    assert len(result) >= 1
    assert result[0]["duration"] >= 1.0


def test_detect_non_silent_audio(tmp_path):
    audio = Sine(440).to_audio_segment(duration=2000)

    audio_path = tmp_path / "tone.wav"
    audio.export(audio_path, format="wav")

    detector = SilenceDetector()

    result = detector.detect(str(audio_path))

    assert result == []


def test_is_silent(tmp_path):
    audio = AudioSegment.silent(duration=2000)

    audio_path = tmp_path / "silent.wav"
    audio.export(audio_path, format="wav")

    detector = SilenceDetector()

    assert detector.is_silent(str(audio_path)) is True


def test_is_not_silent(tmp_path):
    audio = Sine(440).to_audio_segment(duration=2000)

    audio_path = tmp_path / "tone.wav"
    audio.export(audio_path, format="wav")

    detector = SilenceDetector()

    assert detector.is_silent(str(audio_path)) is False
