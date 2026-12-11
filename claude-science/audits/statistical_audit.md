# Audit D — Statistical Validity

Date: 2026-12-11.

| # | Item | Evidence | Status | Severity |
|---|---|---|---|---|
| S1 | Paired design: private vs non-private share seeds and splits | `o2b_paired.json` `per_seed`; `o2b_paired_summary.py:25` | VERIFIED (structure) | — |
| S2 | Intervals are 95 % Student-t over seed differences | `o2b_paired_summary.py`, `run_statistics.py:52-70` | PARTIALLY VERIFIED (code read, not re-run) | major |
| S3 | Verdict rule pre-specified: PASS if CI upper ≤ target, FAIL if CI lower > target, else INCONCLUSIVE | `check_objectives.py:379`; `validate_paper.py` group D | VERIFIED | — |
| S4 | Seed counts fixed before each comparison, never increased after seeing results | manuscript; Q&A | UNVERIFIED (no independent record besides git history) | major |
| S5 | Five seeds for headline comparisons; three for scaling grids, recipe, ablation | `05_EXPERIMENTAL_RESULTS.md` | VERIFIED | — |
| S6 | Power: eICU k-gaps unresolved, ~25 seeds needed | manuscript limitation | stated, not re-derived | minor |
| S7 | Multiple comparisons | many paired tests; no correction reported | UNVERIFIED need (Q-S2) | minor |
| S8 | Primary metric declared in advance (AUROC for O2b; AUPRC for the k-law) | manuscript; pre-registration | PARTIALLY VERIFIED (`PREREGISTRATION_EICU.md` exists in repo) | major |
| S9 | Pre-registered eICU forecast frozen before corpus build | `document/01_planning/PREREGISTRATION_EICU.md`, git history | PARTIALLY VERIFIED (in-repo only) | major |
| S10 | Fusion F3 criterion vs JSON auto-verdict wording | `fusbal_test_n0.4.json` | INCONSISTENT wording (Q-S3) | minor |
| S11 | LiRA AUCs: per-seed means and CIs | `lira_vitaldb_person_*.csv` | VERIFIED (means recomputed) | — |
| S12 | Difficulty floor used to separate membership from difficulty | `mia_difficulty_floor.py` | PARTIALLY VERIFIED | major for audit claims |
| S13 | Rounding in text matches sources | `validate_paper.py` group C | VERIFIED after correcting one conclusion interval (4.7 → 4.6) | — |
| S14 | One-parameter k-law fit and out-of-sample check | `klaw_theory_check.py:39`; JSON | VERIFIED (values read) | — |
| S15 | Test-set use: evaluation only, no selection on test | trainer evaluation path | UNVERIFIED in code here | critical |
