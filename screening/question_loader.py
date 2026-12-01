import json
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_QUESTIONS_PATH = PROJECT_ROOT / "data" / "hr_screening" / "screening_questions.json"
DEFAULT_CATEGORY_MAPPING_PATH = PROJECT_ROOT / "data" / "hr_screening" / "category_mapping.json"
DEFAULT_TEMPLATES_PATH = PROJECT_ROOT / "data" / "hr_screening" / "question_templates.json"


def _read_json_file(file_path: Path) -> Any:
    if not file_path.is_file():
        raise FileNotFoundError(f"Screening file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return data



def load_screening_questions(
    file_path: Optional[str | Path] = None
) -> List[Dict[str, Any]]:
    """Load screening questions from the current or legacy JSON format."""

    path = Path(file_path) if file_path else DEFAULT_QUESTIONS_PATH
    data = _read_json_file(path)

    # Support the current versioned dataset format.
    if isinstance(data, dict):
        if "questions" not in data:
            raise ValueError(
                "Screening dataset must contain a 'questions' array."
            )
        questions = data["questions"]

    # Support legacy list-based datasets.
    elif isinstance(data, list):
        questions = data

    else:
        raise ValueError(
            "Screening questions dataset must be a list "
            "or a dictionary containing a questions array."
        )

    if not isinstance(questions, list):
        raise ValueError("'questions' must be a list of question objects.")

    normalized_questions = []

    for index, question in enumerate(questions):
        if not isinstance(question, dict):
            raise ValueError(
                f"Question at index {index} must be a JSON object."
            )

        normalized = dict(question)

        # Preserve backward compatibility with existing consumers.
        normalized.setdefault(
            "target_roles",
            normalized.get("role", [])
        )

        normalized.setdefault(
            "question_type",
            normalized.get("expected_answer_type")
        )

        normalized_questions.append(normalized)

    return normalized_questions


def load_category_mapping(file_path: Optional[str | Path] = None) -> Dict[str, Any]:
    """Load screening categories and role mappings from JSON dataset."""
    path = Path(file_path) if file_path else DEFAULT_CATEGORY_MAPPING_PATH
    data = _read_json_file(path)

    if not isinstance(data, dict):
        raise ValueError("Category mapping dataset must be a JSON dictionary.")

    return data


def load_question_templates(file_path: Optional[str | Path] = None) -> List[Dict[str, Any]]:
    """Load parameterized question templates list from JSON dataset."""
    path = Path(file_path) if file_path else DEFAULT_TEMPLATES_PATH
    data = _read_json_file(path)

    if not isinstance(data, list):
        raise ValueError("Question templates dataset must be a list of template objects.")

    return data


def get_questions_by_category(
    category: str,
    questions: Optional[List[Dict[str, Any]]] = None,
    file_path: Optional[str | Path] = None
) -> List[Dict[str, Any]]:
    """Filter screening questions by category name (case-insensitive)."""
    dataset = questions if questions is not None else load_screening_questions(file_path)
    target = category.strip().lower()
    return [q for q in dataset if str(q.get("category", "")).strip().lower() == target]


def get_questions_by_role(
    role: str,
    questions: Optional[List[Dict[str, Any]]] = None,
    include_general: bool = True,
    file_path: Optional[str | Path] = None
) -> List[Dict[str, Any]]:
    """Filter screening questions relevant to a specific job role."""
    dataset = questions if questions is not None else load_screening_questions(file_path)
    target = role.strip().lower()

    filtered = []
    for q in dataset:
        target_roles = [
    str(r).strip().lower()
    for r in q.get("target_roles", q.get("role", []))
]
        if target in target_roles or (include_general and "general" in target_roles):
            filtered.append(q)

    return filtered


def get_knockout_questions(
    role: Optional[str] = None,
    questions: Optional[List[Dict[str, Any]]] = None,
    file_path: Optional[str | Path] = None
) -> List[Dict[str, Any]]:
    """Retrieve knockout screening questions, optionally filtered by role."""
    dataset = questions if questions is not None else load_screening_questions(file_path)
    candidates = dataset if role is None else get_questions_by_role(role, questions=dataset)
    return [q for q in candidates if bool(q.get("is_knockout", False))]


def render_template(
    template: Dict[str, Any],
    **kwargs: Any
) -> Dict[str, Any]:
    """Render a parameterized question template with provided arguments."""
    template_text = template.get("template_text", "")
    parameters = template.get("parameters", [])

    missing = [param for param in parameters if param not in kwargs]
    if missing:
        raise ValueError(f"Missing required parameters for template {template.get('template_id')}: {missing}")

    rendered_text = template_text.format(**kwargs)

    result = dict(template)
    result["rendered_question"] = rendered_text
    result["applied_parameters"] = kwargs
    return result


class QuestionLoader:
    """Convenience class to load and query screening datasets with caching."""

    def __init__(
        self,
        questions_path: Optional[str | Path] = None,
        categories_path: Optional[str | Path] = None,
        templates_path: Optional[str | Path] = None
    ) -> None:
        self.questions_path = questions_path
        self.categories_path = categories_path
        self.templates_path = templates_path
        self._questions = load_screening_questions(questions_path)
        self._categories = load_category_mapping(categories_path)
        self._templates = load_question_templates(templates_path)

    @property
    def questions(self) -> List[Dict[str, Any]]:
        return self._questions

    @property
    def categories(self) -> Dict[str, Any]:
        return self._categories

    @property
    def templates(self) -> List[Dict[str, Any]]:
        return self._templates

    def by_category(self, category: str) -> List[Dict[str, Any]]:
        return get_questions_by_category(category, self._questions)

    def by_role(self, role: str, include_general: bool = True) -> List[Dict[str, Any]]:
        return get_questions_by_role(role, self._questions, include_general=include_general)

    def knockout_questions(self, role: Optional[str] = None) -> List[Dict[str, Any]]:
        return get_knockout_questions(role, self._questions)

    def render(self, template_id: str, **kwargs: Any) -> Dict[str, Any]:
        for tpl in self._templates:
            if tpl.get("template_id") == template_id:
                return render_template(tpl, **kwargs)
        raise ValueError(f"Template with id '{template_id}' not found.")
