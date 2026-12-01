
import json
from pathlib import Path

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json

from eligibility.eligibility_engine import evaluate_candidate

REPORTS_DIR = PROJECT_ROOT / "outputs" / "ats_scoring"


def main():
    report_files = sorted(
        REPORTS_DIR.glob("*JD01*ats_report.json")
    )

    if not report_files:
        print("No JD01 ATS reports found.")
        return

    print("\nZECPath AI - ELIGIBILITY DECISION ENGINE")
    print("=" * 55)

    for report_file in report_files:
        with report_file.open("r", encoding="utf-8") as file:
            candidate_report = json.load(file)

        result = evaluate_candidate(candidate_report)

        print(f"\nCandidate: {report_file.name}")
        print(f"ATS Score: {result.ats_score}")
        print(f"Eligibility: {result.eligibility_status}")

        if result.passed_checks:
            print("Passed checks:")
            for check in result.passed_checks:
                print(f"  + {check}")

        if result.rejection_reasons:
            print("Rejection reasons:")
            for reason in result.rejection_reasons :
                print(f"  - {reason}")

        if result.review_reasons:
            print("Review reasons:")
            for reason in result.review_reasons:
                print(f"  - {reason}")

        print("-" * 55)


if __name__ == "__main__":
    main()
