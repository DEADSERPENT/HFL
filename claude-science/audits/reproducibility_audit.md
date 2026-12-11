# Audit E — Reproducibility

Date: 2026-12-11.

| # | Item | Evidence | Status | Severity |
|---|---|---|---|---|
| R1 | Manuscript compiles | `validate_paper.py` A (tectonic) | VERIFIED | — |
| R2 | All figures regenerate from data, pixel-identical | `validate_paper.py` B | VERIFIED (after fixing the `fig4_lira` name clash) | — |
| R3 | Headline numbers match result files | `validate_paper.py` C (69 checks) | VERIFIED | — |
| R4 | Code regression suite passes | `SIMULATORS/tests/test_regression.py`, 17/17 on vitaldb, wear, eicu | VERIFIED | — |
| R5 | Exact command per headline run recorded | `run_metadata_*.json` argv, packages, dataset fingerprint | VERIFIED | — |
| R6 | Exact code per headline run recoverable | git commit recorded but `dirty: True` | **UNVERIFIED** (Q-R1) | minor–major |
| R7 | Summary JSONs regenerate from per-seed outputs | Level 2 scripts | UNVERIFIED (not run; scripts write in place) | major |
| R8 | Experiments rerunnable | Level 3 drivers, resumable | UNVERIFIED (GPU-days, restricted data) | — |
| R9 | Environment specified | `hfl_env/` Python 3.11.18, torch 2.5.1, opacus 1.5.4; RUNBOOK | PARTIALLY VERIFIED (no lock file checked) | minor |
| R10 | Third-party access to data | VitalDB, WEAR open; eICU credentialed | NOT APPLICABLE to authors; limits independent reproduction | — |
| R11 | Pre-fix results cannot be quoted by mistake | `_archive_pre_dpfix_20261022/` separated | PARTIALLY VERIFIED | major |
| R12 | Code and results availability at publication | Data Availability statement: "released upon publication" | stated | — |
