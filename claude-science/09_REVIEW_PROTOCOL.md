# 09 — Independent Review Protocol

How an independent reviewer (human or AI) should examine this research.

## 1. Principles

- Start from the evidence, not the narrative: result files and code before prose.
- A claim is only as strong as the weakest link between manuscript, code and result file.
- Negative and inconclusive results are findings, not defects to explain away.
- Record every disagreement with its source path; never fix results in prose.
- Do not access, request or reproduce restricted data (`04_DATASETS_AND_ETHICS.md`).

## 2. Status vocabulary (use exactly these words)

| Status | Meaning | Minimum evidence |
|---|---|---|
| **VERIFIED** | Checked independently against code, result files or a derivation, and found to hold | Path:line or file + what was checked + date |
| **PARTIALLY VERIFIED** | Some components checked; others rely on the manuscript, a summary file or an earlier session | List of what was and was not checked |
| **UNVERIFIED** | Not yet checked | — |
| **INCONSISTENT** | Two sources disagree (e.g. manuscript vs code) | Both sources cited |
| **NOT APPLICABLE** | Requirement does not apply | Reason |

Severity: **critical** (invalidates a headline claim or a privacy guarantee),
**major** (changes a conclusion or requires a manuscript correction),
**minor** (wording, documentation, presentation).

## 3. Review passes

| Pass | Question | Start from | Output |
|---|---|---|---|
| A. Differential privacy | Does the implemented mechanism, under its stated assumptions, give the stated (ε, δ) per patient? | `03_PRIVACY_METHODOLOGY.md`, `patient_dp.py`, `audits/privacy_audit.md` | `templates/privacy_verification_template.md` |
| B. Federated learning | Do aggregation, compression and topology behave as described? | `02_SYSTEM_ARCHITECTURE.md`, `hfl_trainer.py`, `compression.py` | `templates/experiment_review_template.md` |
| C. Medical AI | Are tasks, splits, leakage controls and metrics clinically sound? | `04_DATASETS_AND_ETHICS.md`, preprocessing code | peer review template |
| D. Statistics | Are intervals, pairing, seed counts and verdict rules correct and pre-specified? | `05_EXPERIMENTAL_RESULTS.md`, `o2b_paired_summary.py`, `check_objectives.py` | `audits/statistical_audit.md` |
| E. Reproducibility | Can the numbers be regenerated? | `07_REPRODUCIBILITY.md`, `validate_paper.py` | `audits/reproducibility_audit.md` |
| F. Writing | Are claims scoped as the evidence allows? | `PLDP/sections/*.tex`, `evidence/claim_to_experiment_matrix.md` | `templates/paper_revision_template.md` |
| G. Publication readiness | Are venue requirements, ethics statements, data/code availability in place? | `audits/publication_audit.md` | checklist |

## 4. Procedure for each claim

1. Find the claim in `evidence/claim_to_experiment_matrix.md` (or add it).
2. Open the cited result file; recompute the number if possible.
3. Open the cited code; confirm the experiment measures what the claim says.
4. Compare with the manuscript wording, including scope qualifiers
   (partition, encoder configuration, unit, budget).
5. Assign a status and severity; write the result to `reports/`.

## 5. Specific high-value checks (open as of 2026-12-11)

1. Error-feedback residual shared across clients (I-1): decide whether the
   manuscript or the code should change, and whether utility numbers depend on it.
2. Independent re-run of the privacy accountant for every client of the
   headline runs (the 2026-11 audit was by an earlier session).
3. Wording of "ε ≤ 0.9 (1.0 including the conformal release)" vs the populations
   each budget protects (Q-P1).
4. Systematic literature search for the novelty claim of gap 1.
5. Whether `partitions/eicu_a1/` in git conflicts with the eICU DUA (authors' call).

## 6. Output

Write each review to `reports/YYYY-MM-DD_<pass>_<topic>.md` using a template
from `templates/`. Update `evidence/unresolved_questions.md`.
