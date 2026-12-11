# Results Traceability

How each headline number travels from a training run to the manuscript, and
which check guards each step.

```
hfl_trainer.py run (argv, commit, packages in run_metadata_*.json)
   └─► per-seed outputs: run_test.json (test metrics), privacy_total_*.json (ε)
          └─► summary script (o2b_paired_summary.py, lit_baselines_summary.py,
              klaw_theory_check.py, check_objectives.py)
                 └─► summary JSON (o2b_paired.json, lit_paired.json,
                     klaw_theory_check.json, objectives_*.json)
                        ├─► RESULTS_FINAL.md (human-written record, 2026-10-30 / 11-04)
                        ├─► paper/figures/*.py ─► figures
                        └─► PLDP/sections/*.tex (typed by hand)
                               └─► PLDP/validate_paper.py re-reads the summary JSON
                                   and checks the typed number (since 2026-12-11)
```

| Step | Guard | Status |
|---|---|---|
| Run → per-seed outputs | `run_metadata_*.json` records argv, git commit (dirty), package versions, dataset fingerprint | PARTIALLY VERIFIED — dirty trees |
| Per-seed → summary JSON | Summary scripts; not re-run for this package | UNVERIFIED here (Level 2 of `../07_REPRODUCIBILITY.md`) |
| Summary JSON → manuscript text | `PLDP/validate_paper.py` group C (69 number checks) | VERIFIED 2026-12-11 |
| Summary JSON → figures | `validate_paper.py` group B (pixel-identical regeneration) | VERIFIED 2026-12-11 |
| Verdicts (PASS/FAIL/INCONCLUSIVE) | `validate_paper.py` group D; interval rule in `check_objectives.py:379` | VERIFIED 2026-12-11 |
| Pre-fix results excluded | Archived in `_archive_pre_dpfix_20261022/` | Not checked automatically |

Corrections found by the traceability check on 2026-12-11:
- Conclusion interval for the eICU cost was printed [1.6, 4.7]; the source gives
  [1.554, 4.649] → [1.6, 4.6]. Corrected in `PLDP/` and `paper/` (uncommitted at writing).
