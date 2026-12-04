
import re


class IntentClassifier:
    """
    Classifies a candidate's response based on the HR question
    and the candidate's answer.
    """

    INTENT_PATTERNS = {
        "salary_expectation": [
            r"\bsalary\b",
            r"\bexpected\s+(?:salary|ctc|package)\b",
            r"\bcompensation\b",
            r"\bpay\s+expectation\b",
            r"\b\d+\s*(?:lpa|lakhs?|per\s+annum)\b",
        ],
        "availability": [
            r"\bavailability\b",
            r"\bjoining\s+date\b",
            r"\bwhen\s+can\s+you\s+join\b",
            r"\bnotice\s+period\b",
            r"\bimmediately\b",
            r"\bavailable\s+to\s+join\b",
        ],
        "experience": [
            r"\bexperience\b",
            r"\bworked\s+(?:at|with|on|for)\b",
            r"\bprevious\s+job\b",
            r"\bprofessional\s+background\b",
            r"\byears?\s+of\s+work\b",
        ],
        "skills": [
            r"\bskills?\b",
            r"\bprogramming\s+languages?\b",
            r"\btechnologies\b",
            r"\bframeworks?\b",
            r"\btools?\s+(?:do\s+you\s+know|have\s+you\s+used)\b",
        ],
        "education": [
            r"\beducation\b",
            r"\bdegree\b",
            r"\bgraduat(?:e|ed|ion)\b",
            r"\bcollege\b",
            r"\buniversity\b",
            r"\bqualification\b",
        ],
    }

    def _matches_intent(self, text: str, intent: str) -> bool:
        patterns = self.INTENT_PATTERNS[intent]

        return any(
            re.search(pattern, text, re.IGNORECASE)
            for pattern in patterns
        )

    def classify(self, question: str, answer: str) -> str:
        """
        Classify the candidate's response using the HR question.
        """

        if not answer or not answer.strip():
            return "unknown"

        if not question or not question.strip():
            return "general"

        question = question.strip()

        for intent in self.INTENT_PATTERNS:
            if self._matches_intent(question, intent):
                return intent

        return "general"
