import json
import pytest
from pathlib import Path

from screening.question_loader import (
    load_screening_questions,
    load_category_mapping,
    load_question_templates,
    get_questions_by_category,
    get_questions_by_role,
    get_knockout_questions,
    render_template,
    QuestionLoader,
    DEFAULT_QUESTIONS_PATH,
    DEFAULT_CATEGORY_MAPPING_PATH,
    DEFAULT_TEMPLATES_PATH,
)


def test_dataset_files_exist():
    assert DEFAULT_QUESTIONS_PATH.is_file(), f"Missing {DEFAULT_QUESTIONS_PATH}"
    assert DEFAULT_CATEGORY_MAPPING_PATH.is_file(), f"Missing {DEFAULT_CATEGORY_MAPPING_PATH}"
    assert DEFAULT_TEMPLATES_PATH.is_file(), f"Missing {DEFAULT_TEMPLATES_PATH}"


def test_screening_questions_schema():
    questions = load_screening_questions()
    assert isinstance(questions, list)
    assert len(questions) > 0

    required_keys = {"question_id", "category", "target_roles", "question_text", "question_type"}
    for q in questions:
        assert required_keys.issubset(q.keys())
        assert isinstance(q["target_roles"], list)
        assert len(q["target_roles"]) > 0
        assert len(q["question_text"].strip()) > 0


def test_category_mapping_schema():
    mapping = load_category_mapping()
    assert isinstance(mapping, dict)
    assert "categories" in mapping
    assert "role_mappings" in mapping

    categories = mapping["categories"]
    assert "technical" in categories
    assert "experience" in categories
    assert "work_authorization" in categories

    for cat_name, cat_info in categories.items():
        assert "display_name" in cat_info
        assert "default_weight" in cat_info
        assert 0.0 <= cat_info["default_weight"] <= 1.0


def test_question_templates_schema():
    templates = load_question_templates()
    assert isinstance(templates, list)
    assert len(templates) > 0

    required_keys = {"template_id", "category", "template_text", "parameters"}
    for tpl in templates:
        assert required_keys.issubset(tpl.keys())
        assert isinstance(tpl["parameters"], list)
        for param in tpl["parameters"]:
            assert f"{{{param}}}" in tpl["template_text"]


def test_filter_by_category():
    questions = load_screening_questions()
    tech_questions = get_questions_by_category("technical", questions)
    assert len(tech_questions) > 0
    assert all(q["category"].lower() == "technical" for q in tech_questions)


def test_filter_by_role():
    questions = load_screening_questions()
    python_questions = get_questions_by_role("Python Developer", questions, include_general=True)
    assert len(python_questions) > 0
    for q in python_questions:
        target_roles_lower = [r.lower() for r in q["target_roles"]]
        assert "python developer" in target_roles_lower or "general" in target_roles_lower


def test_knockout_questions():
    questions = [
        {
            "question_id": "Q001",
            "role": ["Python Developer"],
            "is_knockout": True,
            "allow_knockout_configuration": True
        },
        {
            "question_id": "Q002",
            "role": ["Python Developer"],
            "is_knockout": False,
            "allow_knockout_configuration": True
        },
        {
            "question_id": "Q003",
            "role": ["Python Developer"],
            "is_knockout": False,
            "allow_knockout_configuration": False
        }
    ]

    knockouts = get_knockout_questions(questions=questions)

    assert len(knockouts) == 1
    assert knockouts[0]["question_id"] == "Q001"
    assert all(q["is_knockout"] is True for q in knockouts)


def test_dataset_has_no_default_knockout_questions():
    questions = load_screening_questions()

    knockouts = get_knockout_questions(questions=questions)

    # No question should be an active knockout by default.
    assert knockouts == []



def test_render_template():
    templates = load_question_templates()
    tpl = next(t for t in templates if t["template_id"] == "TPL_TECH_EXP_01")

    rendered = render_template(tpl, skill="FastAPI")
    assert "FastAPI" in rendered["rendered_question"]
    assert rendered["applied_parameters"]["skill"] == "FastAPI"


def test_render_template_missing_params():
    templates = load_question_templates()
    tpl = next(t for t in templates if t["template_id"] == "TPL_TECH_EXP_01")

    with pytest.raises(ValueError) as exc:
        render_template(tpl)
    assert "Missing required parameters" in str(exc.value)


def test_question_loader_class():
    loader = QuestionLoader()
    assert len(loader.questions) > 0
    assert "categories" in loader.categories
    assert len(loader.templates) > 0

    exp_questions = loader.by_category("experience")
    assert len(exp_questions) > 0

    rendered = loader.render("TPL_EXP_ROLE_01", role="Data Engineer")
    assert "Data Engineer" in rendered["rendered_question"]


def test_file_not_found(tmp_path):
    missing_file = tmp_path / "non_existent.json"
    with pytest.raises(FileNotFoundError):
        load_screening_questions(missing_file)


def test_invalid_json_format(tmp_path):
    bad_file = tmp_path / "invalid.json"
    bad_file.write_text(json.dumps({"not_a_list": True}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_screening_questions(bad_file)
