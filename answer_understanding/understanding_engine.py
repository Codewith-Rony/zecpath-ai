
from uuid import uuid4
from datetime import datetime, timezone
from pathlib import Path
import json

from jsonschema import validate

from answer_understanding.intent_classifier import IntentClassifier
from answer_understanding.entity_extractor import EntityExtractor
from answer_understanding.answer_validator import AnswerValidator


class UnderstandingEngine:
    """
    Coordinates intent classification, entity extraction
    and answer validation.
    """

    def __init__(self, schema_path=None):
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        self.answer_validator = AnswerValidator()

        self.schema_path = schema_path or (
            Path(__file__).resolve().parents[1]
            / "schemas"
            / "semantic_answer.schema.json"
        )

        with open(self.schema_path, "r", encoding="utf-8") as file:
            self.schema = json.load(file)

    def understand(
        self,
        question: str,
        answer: str,
        question_id: str
    ) -> dict:

        intent = self.intent_classifier.classify(
            question,
            answer
        )

        entities = self.entity_extractor.extract(answer)

        validation = self.answer_validator.validate(
            question,
            answer,
            intent,
            entities
        )

        result = {
            "answer_id": str(uuid4()),
            "question_id": question_id,
            "original_answer": answer,
            "intent": intent,
            "entities": entities,
            "answer_status": validation["answer_status"],
            "is_off_topic": validation["is_off_topic"],
            "missing_information": validation["missing_information"],
            "confidence": 0.0
        }

        validate(instance=result, schema=self.schema)

        return result
