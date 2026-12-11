# Unresolved Questions

Open issues with source, severity and owner. Close an item by recording the
evidence and date, never by deleting it.

| ID | Question | Source | Severity | Status | Owner |
|---|---|---|---|---|---|
| Q-I1 | The error-feedback residual is shared across clients in code (`hfl_trainer.py:498`, `compression.py:44-48, 69-73`) but described as local per client (`method.tex:204, 266`). Fix the description or the code? Do utility/uplink numbers depend on it? | Implementation audit I-1 | **major** (description of the algorithm; privacy unaffected by post-processing argument) | OPEN | Authors |
| Q-D1 | `SIMULATORS/data/processed/partitions/eicu_a1/` (564 files incl. per-hospital `partition_meta.json`) is tracked and pushed (commit `e81251b`) despite the project data policy. Untrack? Rewrite history before going public? Does it raise a DUA question? | `../04_DATASETS_AND_ETHICS.md` §5 | **major** (policy/compliance) | OPEN | Authors |
| Q-P1 | "ε ≤ 0.9 (1.0 including the conformal release)": the conformal threshold uses the validation cohort, which is also unprotected through checkpoint selection. Which population does 1.0 describe? | `../03_PRIVACY_METHODOLOGY.md` §7 | minor–major (wording) | OPEN | Authors |
| Q-P2 | Independent recomputation of ε per client for the final headline runs (earlier audit 2026-11-02/04 was by a previous session) | `RESULTS_FINAL.md` §8b-c | major if it fails | OPEN | Reviewer |
| Q-P3 | Can the number of non-zero coordinates (and thus payload size) vary with the data? With Gaussian noise on all head coordinates it should be constant (k fixed), but this is untested | `compression.py:52-66` | minor | OPEN | Reviewer |
| Q-S1 | Seed counts (3) for the k-law and recipe sweep: are the trend claims worded within what 3 seeds resolve? | `05_EXPERIMENTAL_RESULTS.md` §4-5 | minor | OPEN | Reviewer |
| Q-S2 | Multiple comparisons: many paired tests are reported; is any family-wise correction needed for the claims made? | manuscript §VI | minor | OPEN | Reviewer |
| Q-S3 | `fusbal_test_n0.4.json` has an automatic verdict "within noise, not reportable" while the manuscript reports the pre-registered paired test (p = 0.019, 5/5 seeds). Is the pre-registered criterion documented? | `05_EXPERIMENTAL_RESULTS.md` §6 | minor | OPEN | Authors |
| Q-R1 | Headline runs record `git.dirty = True`; can the exact code be reconstructed? | `run_metadata_*.json` | minor–major for reproducibility | OPEN | Authors |
| Q-L1 | Novelty claim of gap 1 ("none states its guarantee over an individual whose records are grouped before clipping") is not backed by a systematic search | `../08_LITERATURE_REVIEW.md` §2 | major for review | OPEN | Reviewer |
| Q-E1 | Is an ethics approval / waiver statement required by the target journal? Not documented in the repository | `../04_DATASETS_AND_ETHICS.md` §3 | minor | OPEN | Authors |
| Q-M1 | Is the failed k = 1 control of the matched-budget VitalDB grid (+0.0398) reported? | `05_EXPERIMENTAL_RESULTS.md` §4 | minor | CLOSED 2026-12-11 — yes, `PLDP/sections/results.tex:346` and its table | — |
| Q-C1 | Stale code comments: `patient_dp.py:55` ("RDP accountant") and `:192-194` (σ 35.1 / 11.7) | `../06_CODEBASE_MAP.md` §4 | minor | OPEN | Authors |
| Q-A1 | The Acknowledgment (where IEEE policy expects an AI-use disclosure and any funding statement) was removed on 2026-11-04 (`PLDP/sections/backmatter.tex:19-21`). Restore a disclosure before submission? | `../audits/publication_audit.md` P12 | major for IEEE submission | OPEN | Authors |
