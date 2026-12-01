
import re


class TranscriptNormalizer:
    """Normalize speech-to-text output."""

    FILLER_WORDS = {
        "um",
        "uh",
        "erm",
        "hmm"
    }

    def normalize(self, text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Transcript must be a string.")

        if not text.strip():
            return ""

        # Remove unnecessary whitespace.
        text = re.sub(r"\s+", " ", text).strip()

        # Remove standalone filler words.
        for word in self.FILLER_WORDS:
            text = re.sub(
                rf"\b{re.escape(word)}\b",
                "",
                text,
                flags=re.IGNORECASE
            )

        # Remove spaces before punctuation.
        text = re.sub(r"\s+([,.!?;:])", r"\1", text)

        # Clean repeated spaces again.
        text = re.sub(r"\s+", " ", text).strip()

        # Normalize first letter capitalization.
        if text:
            text = text[0].upper() + text[1:]

        # Add final punctuation when missing.
        if text and text[-1] not in ".!?":
            text += "."

        return text
