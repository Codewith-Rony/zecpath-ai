
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class CandidateEligibilityResult(BaseModel):
    """Structured eligibility decision for a candidate."""

    candidate_id: Optional[str] = None
    candidate_name: str
    job_role: str

    ats_score: Optional[float] = None

    eligibility_status: Literal["Eligible", "Review", "Rejected"]

    passed_checks: List[str] = Field(default_factory=list)
    rejection_reasons: List[str] = Field(default_factory=list)
    review_reasons: List[str] = Field(default_factory=list)
