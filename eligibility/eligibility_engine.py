
import json
import re
from pathlib import Path
from .schemas import CandidateEligibilityResult

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "eligibility_rules.json"


def normalize_skill(skill):
    """Normalize skill names for consistent comparison."""
    value = re.sub(r"[^a-z0-9+#.]", "", str(skill).lower())

    aliases = {
        "restapi": "restapis",
        "restapis": "restapis",
        "javascript": "javascript",
        "js": "javascript",
        "postgresql": "postgresql",
    }

    return aliases.get(value, value)


def load_eligibility_rules(config_path=None):
    """Load recruiter-defined eligibility rules from JSON."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if not path.is_file():
        raise FileNotFoundError(
            f"Eligibility configuration not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        rules = json.load(file)

    if not isinstance(rules, dict) or not rules:
        raise ValueError("Eligibility configuration must be a non-empty object.")

    return rules


def evaluate_candidate(
    candidate_report,
    candidate_profile=None,
    config_path=None
):
    """
    Evaluate a candidate against recruiter-defined eligibility rules.

    Returns Eligible, Review, or Rejected.
    """
    candidate_profile = candidate_profile or {}

    rules_by_role = load_eligibility_rules(config_path)

    role = candidate_report.get("job_role")

    if not role or role not in rules_by_role:
        raise ValueError(f"No eligibility rules configured for role: {role}")

    rules = rules_by_role[role]

    rejection_reasons = []
    review_reasons = []
    passed_checks = []

    # 1. ATS score check
    ats_score = candidate_report.get("ats_score")
    minimum_score = rules["minimum_ats_score"]

    if ats_score is None:
        review_reasons.append("ATS score is unavailable.")
    elif ats_score < minimum_score:
        rejection_reasons.append(
            f"ATS score {ats_score} is below the minimum {minimum_score}."
        )
    else:
        passed_checks.append("Minimum ATS score satisfied.")

    # 2. Mandatory skill check
    skill_analysis = candidate_report.get("skill_analysis") or {}
    resume_skills = skill_analysis.get("resume_skills")

    if resume_skills is None:
        review_reasons.append("Extracted resume skills are unavailable.")
    else:
        candidate_skills = {
            normalize_skill(skill) for skill in resume_skills
        }

        for skill in rules.get("mandatory_skills", []):
            if normalize_skill(skill) not in candidate_skills:
                rejection_reasons.append(
                    f"Missing mandatory skill: {skill}."
                )

        if not any(
            reason.startswith("Missing mandatory skill:")
            for reason in rejection_reasons
        ):
            passed_checks.append("All mandatory skills satisfied.")

    # 3. Experience range check
    experience_analysis = candidate_report.get("experience_analysis") or {}
    timeline = experience_analysis.get("timeline_analysis") or {}

    experience_years = timeline.get("total_experience_years")
    experience_rules = rules["experience"]

    minimum_years = experience_rules["minimum_years"]
    maximum_years = experience_rules["maximum_years"]

    if experience_years is None:
        review_reasons.append("Candidate experience information is unavailable.")
    elif not minimum_years <= experience_years <= maximum_years:
        rejection_reasons.append(
            f"Experience {experience_years} years is outside the "
            f"allowed range of {minimum_years}-{maximum_years} years."
        )
    else:
        passed_checks.append("Experience range satisfied.")

    # 4. Location check
    location_rules = rules.get("location", {})
    candidate_location = candidate_profile.get("location")

    if location_rules.get("required", False):
        if not candidate_location:
            review_reasons.append("Candidate location is unavailable.")
        else:
            allowed_locations = location_rules.get(
                "allowed_locations", []
            )

            if (
                allowed_locations
                and candidate_location.casefold()
                not in [item.casefold() for item in allowed_locations]
            ):
                rejection_reasons.append(
                    f"Location '{candidate_location}' is not permitted."
                )
            else:
                passed_checks.append("Location requirement satisfied.")

    # 5. Availability check
    availability_rules = rules.get("availability", {})

    if availability_rules.get("required", False):
        availability = candidate_profile.get("available")

        if availability is None:
            review_reasons.append("Candidate availability is unknown.")
        elif availability is False:
            rejection_reasons.append(
                "Candidate does not meet the availability requirement."
            )
        else:
            passed_checks.append("Availability requirement satisfied.")

    # 6. Existing ATS manual-review flag
    if candidate_report.get("manual_review_required", False):
        review_reasons.append(
            "ATS report requires manual review due to insufficient coverage."
        )

    # 7. Final decision
    if rejection_reasons:
        decision = "Rejected"
    elif review_reasons:
        decision = "Review"
    else:
        decision = "Eligible"

    return CandidateEligibilityResult(
    candidate_id=candidate_report.get("candidate_id"),
    candidate_name=candidate_report.get(
        "candidate_name",
        candidate_report.get("resume_file", "Unknown")
    ),
    job_role=role,
    ats_score=ats_score,
    eligibility_status=decision,
    passed_checks=passed_checks,
    rejection_reasons=rejection_reasons,
    review_reasons=review_reasons
)
