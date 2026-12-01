
import argparse
import re
import sys
from pathlib import Path

# Add project root to Python module search path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from speech.transcript_processor import TranscriptProcessor

def tokenize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return text.split()


def calculate_wer(reference, hypothesis):
    ref = tokenize(reference)
    hyp = tokenize(hypothesis)

    if not ref:
        raise ValueError("Reference transcript cannot be empty.")

    previous = list(range(len(hyp) + 1))

    for i, ref_word in enumerate(ref, start=1):
        current = [i]

        for j, hyp_word in enumerate(hyp, start=1):
            substitution = previous[j - 1] + (
                ref_word != hyp_word
            )
            insertion = current[j - 1] + 1
            deletion = previous[j] + 1

            current.append(
                min(substitution, insertion, deletion)
            )

        previous = current

    errors = previous[-1]

    return errors / len(ref)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--audio", required=True)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--language", default=None)
    parser.add_argument("--model", default="base")
    parser.add_argument("--initial-prompt", default=None)

    args = parser.parse_args()

    audio_path = Path(args.audio)

    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    processor = TranscriptProcessor(model_name=args.model)

    from datetime import datetime, timezone

    result = processor.process_audio(
    audio_path=str(audio_path),
    session_id="SES_STT_TEST",
    candidate_id="CAN_STT_TEST",
    job_id="JOB_STT_TEST",
    question_id=None,
    recording_started_at=datetime.now(timezone.utc),
    language=args.language,
    initial_prompt=args.initial_prompt
)

    raw_text = result["transcript"]["raw_text"]
    normalized_text = result["transcript"]["normalized_text"]

    wer = calculate_wer(args.reference, raw_text)

    print("\n========== STT EVALUATION ==========")
    print("Detected language:", result["transcript"]["language"])
    print("Reference:", args.reference)
    print("Raw transcript:", raw_text)
    print("Normalized transcript:", normalized_text)
    print(f"Word Error Rate: {wer:.2%}")
    print(f"WER Complement (1 - WER): {1 - wer:.2%}")
    print("Silence ranges:", result["silence_ranges"])
    print("===================================")


if __name__ == "__main__":
    main()
