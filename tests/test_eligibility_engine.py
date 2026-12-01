
import json

from eligibility.eligibility_engine import evaluate_candidate


def create_test_config(tmp_path):
    config = {
        "Python Developer": {
            "minimum_ats_score": 60,
            "mandatory_skills": ["Python", "SQL", "Git"],
            "experience": {
                "minimum_years": 0,
                "maximum_years": 2
            },
            "location": {
                "required": False,
                "allowed_locations": []
            },
            "availability": {
                "required": False
            }
        }
    }

    path = tmp_path / "eligibility_rules.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    return path


def create_candidate():
    return {
        "candidate_name": "Aarav Menon",
        "job_role": "Python Developer",
        "ats_score": 62.81,
        "manual_review_required": False,
        "skill_analysis": {
            "resume_skills": [
                "Python", "SQL", "Git", "JavaScript"
            ]
        },
        "experience_analysis": {
            "timeline_analysis": {
                "total_experience_years": 0.33
            }
        }
    }


def test_eligible_candidate(tmp_path):
    config_path = create_test_config(tmp_path)

    result = evaluate_candidate(
        create_candidate(),
        config_path=config_path
    )

    assert result.eligibility_status == "Eligible"


def test_low_ats_score_rejected(tmp_path):
    config_path = create_test_config(tmp_path)
    candidate = create_candidate()
    candidate["ats_score"] = 45

    result = evaluate_candidate(
        candidate,
        config_path=config_path
    )

    assert result.eligibility_status == "Rejected"  


def test_missing_information_requires_review(tmp_path):
    config_path = create_test_config(tmp_path)
    candidate = create_candidate()
    candidate["experience_analysis"] = {}

    result = evaluate_candidate(
        candidate,
        config_path=config_path
    )

    assert result.eligibility_status == "Review"


def test_missing_mandatory_skill_rejected(tmp_path):
    config_path = create_test_config(tmp_path)
    candidate = create_candidate()
    candidate["skill_analysis"]["resume_skills"].remove("Git")

    result = evaluate_candidate(
        candidate,
        config_path=config_path
    )

    assert result.eligibility_status == "Rejected"

