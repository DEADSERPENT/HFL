# Data Flow

Source: `../06_CODEBASE_MAP.md` §3; `PLDP/figures/fig00_workflow.pdf`.

```
RAW (never in git, never in this workspace)
  VitalDB API · WEAR release · eICU-CRD tables (credentialed)
        │  preprocess_<ds>.py
        ▼
PROCESSED windows + labels + case/person ids   (SIMULATORS/data/processed/<ds>/, git-ignored)
        │  split BY PERSON (never by window) ── make_*_partition*.py
        ├──────────────► public pool (eICU: 20 % of cases, disjoint) ─► pretrain_encoders.py ─► encoders
        ├──────────────► client TRAIN splits ─────────────► private training (hfl_trainer.py)
        ├──────────────► client VALIDATION splits ────────► checkpoint selection (no noise)
        │                                                   + conformal calibration (ε_conf = 0.1)
        └──────────────► TEST splits ─────────────────────► evaluation only
                                                              │
RESULTS (aggregate)  run.csv · run_test.json · privacy_total_*.json · run_metadata_*.json
        │  o2b_paired_summary.py · check_objectives.py · klaw_theory_check.py · lit_baselines_summary.py
        ▼
SUMMARIES  o2b_paired.json · objectives_*.json · klaw_theory_check.json · lit_paired.json
        │  paper/figures/*.py                 │  PLDP/validate_paper.py
        ▼                                     ▼
FIGURES (PLDP/figures)              MANUSCRIPT CHECKS (120 checks)
```

Leakage controls at each split are listed in `../04_DATASETS_AND_ETHICS.md` §2.
