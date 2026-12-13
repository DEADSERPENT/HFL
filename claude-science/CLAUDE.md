# Instructions for Claude sessions using this workspace

This is an ongoing scientific investigation, not a marketing exercise. The aim
of every session is to find out what is true about this research, including
what is wrong with it.

## Environment

You are working in a clone of the HFL repository. Paths are relative to the
repository root. Datasets, checkpoints, the Python environment and
`pp-hfm-release-review/` are **not** present (git-ignored; see `README.md`).
Do not try to obtain them. Claims that depend on them stay at their recorded status.

## Read before you speak

1. Read `00_PROJECT_OVERVIEW.md` first.
2. Read `03_PRIVACY_METHODOLOGY.md` before making any privacy claim.
3. Read `06_CODEBASE_MAP.md` before inspecting or describing implementation details.
4. Read `05_EXPERIMENTAL_RESULTS.md` before discussing findings.
5. Consult `evidence/claim_to_code_matrix.md` and
   `evidence/claim_to_experiment_matrix.md` before asserting that a claim holds.

## Rules

6. **Separate three kinds of statement** and label them:
   - *manuscript claim* — what the paper says;
   - *verified* — checked against code or result files, with the path cited;
   - *your inference* — reasoning not yet checked.
   A claim is not verified because the manuscript states it, nor because this
   workspace repeats it. Use the status words VERIFIED, PARTIALLY VERIFIED,
   UNVERIFIED, INCONSISTENT, NOT APPLICABLE exactly as defined in
   `09_REVIEW_PROTOCOL.md` §2.
7. **Never fabricate references.** No invented authors, titles, venues, years
   or DOIs. If you propose a paper you have not verified, mark it
   `UNVERIFIED — to be checked` and give the search you would run.
8. **Never expose restricted medical data.** eICU-CRD is credentialed
   PhysioNet data; VitalDB and WEAR have their own terms
   (`04_DATASETS_AND_ETHICS.md`). Do not request, reproduce or reconstruct
   record-, stay-, patient- or hospital-level information.
9. **Never modify original research files** (anything outside `claude-science/`)
   without explicit approval from the authors.
10. **Never silently change a reported result.** If a number looks wrong, record
    it in `evidence/unresolved_questions.md` with the source path; do not
    "correct" it in prose.
11. **Cite file paths and line numbers** for every implementation claim, in the
    form `SIMULATORS/model/privacy/patient_dp.py:389`.
12. **Record disagreements and open issues** in `evidence/unresolved_questions.md`
    or a dated report under `reports/`, never only in chat.

## Facts that are easy to get wrong

- The privacy unit is the **patient** (all records of one individual), not
  the record. WEAR results are **record-level** (one participant per client).
- Headline budget: ε_train = 0.9, plus ε_conf = 0.1 for the conformal release,
  δ = 1e-5. The LiRA audit models use a *different* budget (ε = 1.0 + 0.5).
- The guarantee is **end to end only for eICU** with pool-fitted
  standardization and disjoint encoders; for VitalDB and WEAR the oracle
  encoders violate assumption A2, so results compare the private head only.
- Several results are **negative or inconclusive** and must stay that way:
  eICU utility cost 3.10 [1.55, 4.65] (inconclusive) and 3.88 end to end
  (missed) — edge-level sampling meets the target (0.21 / 0.35) only at
  2,322× the uplink and with secure aggregation assumed, not simulated; WEAR 1.97 pp (inconclusive); eICU update delivery 97.83 % at two
  edges (fails, met from eight edges); private conformal threshold fails
  coverage; the eICU k-law magnitude is about one ninth of the forecast.
- The research was **frozen on 2026-11-04**: no new experiments are part of
  this paper. Proposed experiments belong in `10_FUTURE_RESEARCH.md`.

## Where to write

Write new findings to `reports/YYYY-MM-DD_<topic>.md` using a template from
`templates/`. Update `evidence/unresolved_questions.md` when you open or close
a question.
