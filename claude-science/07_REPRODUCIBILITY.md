# 07 — Reproducibility

Three levels, from cheapest to most expensive. Levels 1–2 need no restricted
data and no GPU training.

## Environment

- Python 3.11.18 virtual environment `hfl_env/`; PyTorch 2.5.1+cu121; Opacus 1.5.4.
- ns-3 v3.46.1 (`SIMULATORS/ns3/ns-3-dev/`, Python bindings, flat `from ns import ns` API).
- CloudSim Plus 8.5.6 (`SIMULATORS/cloudsim-plus/`), Maven project `hfl-simulation`.
- LaTeX: `tectonic` (or pdflatex + bibtex) for the manuscript.
- `docs/RUNBOOK.md` describes the original setup (written for an earlier
  phase; its "Python 3.11 (exact)" matches the current environment).

## Level 1 — Check the manuscript against the frozen results (≈ 5 min, no data)

```bash
python3 PLDP/validate_paper.py          # build, figures, 69 numbers, verdicts
python3 PLDP/validate_paper.py --fast   # skip build and figure regeneration
```

Passes 120/120 on 2026-12-11. It recomputes each headline number from
`SIMULATORS/results/` and requires it in the manuscript section that reports it;
it regenerates all 11 figures in a temporary mirror and requires pixel identity.

## Level 2 — Re-derive summaries from per-seed outputs (minutes, no restricted data needed for most)

```bash
python3 SIMULATORS/scripts/o2b_paired_summary.py      # paired O2b intervals
python3 SIMULATORS/scripts/lit_baselines_summary.py   # baseline comparison
python3 SIMULATORS/scripts/klaw_theory_check.py       # A(1-1/k) fit
python3 SIMULATORS/scripts/check_objectives.py --dataset eicu --headline eicu_a1
python3 SIMULATORS/tests/test_regression.py --dataset vitaldb   # also wear, eicu
```

Caution: these scripts **write** their outputs back into `SIMULATORS/results/`.
To avoid modifying original research files, run them on a copy of the
repository. The regression tests need the processed datasets present locally
(eICU requires credentialed access); they passed 17/17 on all three datasets
on 2026-12-11.

## Level 3 — Re-run experiments (GPU-days; restricted data)

Drivers (each resumable; completion markers under `phase5/.dpfix/` or `phase5/.lit/`):

```bash
bash SIMULATORS/scripts/run_dpfix_stageA.sh      # system runs, all corpora
bash SIMULATORS/scripts/run_dpfix_stageBE.sh     # k-law, clipping, MIA targets
bash SIMULATORS/scripts/run_dpfix_stageF.sh      # paired privacy cost
bash SIMULATORS/scripts/run_dpfix_stageF2.sh     # disjoint encoders (VitalDB)
bash SIMULATORS/scripts/run_dpfix_poolnorm.sh    # eICU end to end
bash SIMULATORS/scripts/run_person_vitaldb.sh    # person-level VitalDB
bash SIMULATORS/scripts/run_a1_eicu.sh           # eICU A1 partition
bash SIMULATORS/scripts/run_dpfix_lira.sh        # LiRA audit
bash SIMULATORS/scripts/run_lit_baselines.sh     # HED-FL and FL2DP
```

The exact command of every headline run is stored in its
`run_metadata_*.json` (`argv`), with package versions, device and a dataset
fingerprint.

## Known reproducibility gaps

| Gap | Effect | Status |
|---|---|---|
| Headline runs record `git.dirty = True` | Exact source state not recoverable from git | UNRESOLVED; mitigated by argv + package versions in metadata |
| eICU requires PhysioNet credentialing | Independent reruns need a credentialed reviewer | Inherent |
| GPU nondeterminism | Reruns may differ in the last digits | Not quantified |
| Several summary scripts overwrite results in place | Risk of silently changing frozen results | Use a copy; `validate_paper.py` will flag drift |
| Result files from before the 2026-10-22 mechanism fix | Kept in `SIMULATORS/results/_archive_pre_dpfix_20261022/` | Must never be quoted; all manuscript numbers postdate the fix |
| ns-3 and CloudSim are simulations | Delivery/latency/energy are modeled, not measured on hardware | Disclosed in the manuscript |
| Pre-registration | `document/01_planning/PREREGISTRATION_EICU.md` (eICU forecast) | Repository-internal; not on a public registry (UNVERIFIED timestamp outside git) |
