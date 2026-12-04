
class AnswerValidator:
    """
    Validates candidate answers using the HR question,
    expected intent and extracted entities.
    """

    VAGUE_PHRASES = {
        "i don't know",
        "not sure",
        "some technologies",
        "many things",
        "anything",
        "whatever",
        "i have no idea",
        "maybe"
    }

    OFF_TOPIC_INDICATORS = {
        "yesterday i watched",
        "my favorite movie",
        "the weather is",
        "i went shopping"
    }

    def validate(
        self,
        question: str,
        answer: str,
        intent: str,
        entities: dict
    ) -> dict:

        if not answer or not answer.strip():
            return {
                "answer_status": "empty",
                "is_off_topic": False,
                "missing_information": ["Candidate answer"]
            }

        normalized = answer.lower().strip()

        if any(
            phrase in normalized
            for phrase in self.OFF_TOPIC_INDICATORS
        ):
            return {
                "answer_status": "incomplete",
                "is_off_topic": True,
                "missing_information": [intent]
            }

        if normalized in self.VAGUE_PHRASES:
            return {
                "answer_status": "vague",
                "is_off_topic": False,
                "missing_information": [intent]
            }

        if intent == "skills" and not entities.get("skills"):
            return {
                "answer_status": "incomplete",
                "is_off_topic": False,
                "missing_information": ["skills"]
            }

        if intent == "experience" and not entities.get("experience"):
            return {
                "answer_status": "incomplete",
                "is_off_topic": False,
                "missing_information": ["experience"]
            }

        if intent == "availability" and not entities.get("availability"):
            return {
                "answer_status": "incomplete",
                "is_off_topic": False,
                "missing_information": ["availability"]
            }

        if intent == "salary_expectation" and not entities.get("salary_expectation"):
            return {
                "answer_status": "incomplete",
                "is_off_topic": False,
                "missing_information": ["salary_expectation"]
            }

        return {
            "answer_status": "valid",
            "is_off_topic": False,
            "missing_information": []
        }
