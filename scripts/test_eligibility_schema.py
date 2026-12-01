
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from eligibility.schemas import CandidateEligibilityResult


result = CandidateEligibilityResult(
    candidate_id="T-F01",
    candidate_name="Aarav Menon",
    job_role="Python Developer",
    ats_score=62.81,
    eligibility_status="Eligible",
    passed_checks=[
        "Minimum ATS score satisfied.",
        "All mandatory skills satisfied.",
        "Experience range satisfied."
    ]
)

print(result)
print("\nJSON OUTPUT:")
print(result.model_dump_json(indent=4))
