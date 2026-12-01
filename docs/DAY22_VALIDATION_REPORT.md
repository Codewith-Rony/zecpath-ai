# Day 22 – HR Screening Dataset Review and Validation Report (Revision 2)

**Project**: Zecpath AI – Automated Applicant Tracking System  
**Dataset Directory**: `data/hr_screening/`  
**Report Date**: 2026-11-19  
**Version**: 1.3.0  
**Validation Status**: Verified & Validated (0 Errors, 0 Warnings)

---

## 1. Executive Summary

This report documents the targeted corrections and schema hardening applied to the Day 22 HR Screening Dataset. Following the initial canonical categorization, this review focused on HR domain coverage, temporal availability decomposition, salary schema expressiveness, non-redundant shared question pooling, and knockout safeguard configuration.

The refined dataset comprises:
- **64 Screening Questions** across 6 job roles and 9 canonical categories.
- **15 Question Templates** with strict parameter bindings and configurable knockout policies.
- **1 Unified Category Mapping & Policy Specification** governing scoring weights, normalization, and shared pooling.

No Python application code or unrelated project files were modified.

---

## 2. Targeted Corrections Implemented

### 2.1 Expanded HR Executive & HR Business Partner Coverage
Added 9 high-impact, role-specific questions with unique IDs, canonical categories, and relevant domain tags:
- **Recruitment**:
  - `HRE_REC_001` (`technical`, `numeric`): Requisition concurrency and full lifecycle capacity.
  - `HRE_REC_002` (`technical`, `multiple_choice`): Primary tech/non-tech talent sourcing channels.
- **Onboarding & Verification**:
  - `HRE_ONB_001` (`technical`, `open_ended`): New hire orientation, pre-joining engagement, and BGV coordination.
- **Employee Relations & Grievances**:
  - `HRE_REL_001` (`behavioral`, `open_ended`): Day-to-day employee dispute resolution and attendance queries.
  - `HRBP_REL_001` (`behavioral`, `open_ended`): Investigation of complex employee relations, ethics, and compliance issues.
- **Strategic HR**:
  - `HRBP_STRAT_001` (`technical`, `open_ended`): Partnering with senior business unit leadership to align HR initiatives with business goals.
- **Workforce Planning**:
  - `HRBP_WFP_001` (`technical`, `open_ended`): Headcount capacity forecasting, organizational design, and competency gap analysis.
- **Talent Management**:
  - `HRBP_TLM_001` (`technical`, `open_ended`): Performance appraisal calibration, succession planning, and HiPo identification.
- **Stakeholder Management**:
  - `HRBP_STK_001` (`behavioral`, `open_ended`): Executive influence and managing stakeholder resistance to organizational restructuring.

### 2.2 Decomposition of Notice Period Duration and Earliest Joining Date
Previously, notice-period queries combined notice period length and earliest start date into single compound questions (e.g. *"What is your current notice period, or how soon could you join?"*).
These have been decoupled into distinct, unambiguous questions with appropriate units:
1. **Notice Period Duration** (`PY_NOT_001`, `SD_NOT_001`, `AI_NOT_001`, `SCR_AVAIL_001`, `TPL_AVAIL_NOTICE_01`):
   - Phrased specifically for contractual notice duration.
   - Standardized to `numeric` answer type with explicit unit `"days"`.
2. **Earliest Joining Date** (`PY_NOT_002`, `SD_NOT_002`, `AI_NOT_002`, `SCR_AVAIL_003`, `TPL_AVAIL_JOIN_DATE_01`):
   - Phrased specifically for confirmed availability date or joining commitment.
   - Standardized to `text` or `boolean` confirmation.

### 2.3 Salary Range Schema Enhancement (`SCR_COMP_001`)
- Changed `SCR_COMP_001` `expected_answer_type` from `numeric` to `salary_range`.
- Formulated the standardized `salary_schema` specification incorporated into the dataset and category mapping:
  ```json
  {
    "currency": {
      "type": "string",
      "allowed_currencies": ["INR", "USD", "EUR", "GBP", "CAD", "AUD"],
      "default": "INR"
    },
    "period": {
      "type": "string",
      "allowed_periods": ["annual", "monthly"],
      "default": "annual"
    },
    "minimum_amount": "numeric",
    "maximum_amount": "numeric"
  }
  ```

### 2.4 Shared Question Fallback Architecture (General Questions)
- Verified that questions tagged with role `["General"]` act as universal shared questions across all specific job roles.
- Documented this explicit pooling behavior in `category_mapping.json` (`shared_question_policy`) and `screening_questions.json` (`shared_question_policy`).
- When an ATS user selects questions for a role like *Python Developer*, the selection engine merges role-specific questions with the *General* pool.
- Guaranteed **zero duplication**: General questions are stored once in the shared pool rather than redundantly duplicated per role.

### 2.5 Recruiter-Configured Knockout Safeguard (`TPL_EDU_DEGREE_01`)
- Set `is_knockout: false` by default on `TPL_EDU_DEGREE_01`.
- Added explicit policy documentation:
  `"knockout_policy": "Recruiter-configured knockout only: Knockout evaluation is disabled by default (false). It must only be activated when a recruiter explicitly marks a degree as an absolute mandatory requirement for a job requisition."`

### 2.6 Disentangled Work Authorization and Visa Sponsorship
- Re-architected work authorization questions to prevent conflating statutory legal rights to work with future sponsorship requirements:
  - **Work Authorization** (`SCR_AUTH_001` & `TPL_AUTH_LEGAL_01`):
    *"Are you legally authorized to work in {country}?"* (`boolean`)
  - **Visa Sponsorship** (`SCR_AUTH_002` & `TPL_VISA_SPONSOR_01`):
    *"Will you now or in the future require employment visa sponsorship to work in {country}?"* (`boolean`)

---

## 3. Final Dataset Metrics

| Component | Final Count | Key Characteristics |
| :--- | :--- | :--- |
| **Total Screening Questions** | **64** | 42 Tech roles + 10 HR roles + 12 Shared General questions |
| **Total Question Templates** | **15** | 5 Original + 10 Reusable parameter-bound templates |
| **Canonical Categories** | **9** | `introduction`, `education`, `experience`, `technical`, `location`, `compensation`, `availability`, `behavioral`, `work_authorization` |
| **Supported Job Roles** | **6** | `Python Developer`, `Software Developer`, `AI Engineer`, `HR Executive`, `HR Business Partner`, `General` |
| **Default Scoring Weights Sum** | **1.00** | Pro-rata redistribution enabled for unconfigured/informational categories |
| **Active Default Knockouts** | **0** | All default questions configured with `is_knockout: false` (opt-in per requisition) |

---

## 4. Final Validation Results

An automated validation check executed across all three JSON artifacts produced the following audit trail:

```text
PASS: Category default weights sum exactly to 1.0
PASS: 15 templates validated across categories.
PASS: 64 questions validated across 6 roles and 9 categories.

--- VALIDATION SUMMARY ---
Errors count: 0
Warnings count: 0
```

### Verified Schema Rules:
- [x] Valid JSON syntax in all three files.
- [x] Exactly 64 unique question IDs and 15 unique template IDs.
- [x] Canonical category taxonomy enforced across 100% of records.
- [x] No duplicate question texts across roles or shared questions.
- [x] 100% of template placeholders match their declared parameters list.
- [x] Default scoring weights sum to 1.00.
- [x] No accidental or hardcoded knockout disqualifications in base question records.
- [x] Multilingual scaffolding (`language: "en"`, `translations: {}`) preserved.
