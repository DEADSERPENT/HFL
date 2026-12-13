# 06 — Codebase Map

> Paths relative to the repository root. Line numbers refer to the working tree
> on 2026-12-11 (HEAD `4ade934`). Code was read, not executed, except where
> "tested" is stated. Python environment: `hfl_env/` (Python 3.11.18, PyTorch 2.5.1+cu121, Opacus 1.5.4).

## 1. Top level

| Path | Content |
|---|---|
| `SIMULATORS/` | All research code, configs, results, simulators, tests |
| `PLDP/` | Condensed manuscript (primary), `validate_paper.py` |
| `paper/` | Full-record manuscript and **all figure generators** (`paper/figures/*.py`) |
| `report/` | Thesis-style study report |
| `presentation_notes/` | Talk notes, slide deck |
| `document/` | Planning, phase reports, pre-registration (`01_planning/PREREGISTRATION_EICU.md`) |
| `pp-hfm-release-review/` | 2026-11-02 accounting/release audit (git-ignored; local only) |
| `hfl-dashboard/` | Static results website (not research code) |
| `claude-science/` | This workspace |

## 2. Component table

| Component | File : main symbol (line) | Responsibility | Inputs → outputs | Manuscript | Claim |
|---|---|---|---|---|---|
| Dataset registry | `SIMULATORS/data/loaders/datasets.py`: `DatasetSpec` (29), `get_spec` (212) | Shapes, paths, client counts from metadata (no hard-coded values) | dataset name → spec | §V | all |
| VitalDB preprocessing | `SIMULATORS/data/loaders/preprocess_vitaldb.py`, `fetch_vitaldb.py` | API download, 10-min windows, preop table | raw API → processed arrays | §V-A | corpus stats |
| eICU preprocessing | `SIMULATORS/data/loaders/preprocess_eicu.py`, `eicu_dataset.py` | 24 h, 60-min windows, APACHE, hospital clients | restricted tables → processed arrays (git-ignored) | §V-A | corpus stats |
| WEAR preprocessing | `SIMULATORS/data/loaders/preprocess_wear.py`, `wear_dataset.py` | Inertial + I3D features | raw → arrays | §V-A | WEAR results |
| Corpus validation | `SIMULATORS/data/loaders/validate_corpus.py` | Integrity checks | processed data → report | — | data integrity |
| Person-level VitalDB partition | `SIMULATORS/scripts/make_person_partitions_vitaldb.py`: `main` (57) | One person → one client, person-disjoint splits | case table → partition | §IV-D, Table scope | A1 VitalDB |
| eICU A1 partition | `SIMULATORS/scripts/make_a1_partition_eicu.py`: `main` (57) | Move multi-hospital persons to their main hospital | source partition → `partitions/eicu_a1/` | §IV-D scope on eICU | A1 eICU |
| Public pool split | `SIMULATORS/scripts/make_public_split.py`: `main` (71) | 20 % case-disjoint pool for encoder pretraining | partition → `public_indices.npy`, meta | §IV, A2 | end-to-end eICU |
| Encoder pretraining | `SIMULATORS/model/training/pretrain_encoders.py`: `main` (84) | Centralized encoder pretraining | pool or train indices → checkpoint | §IV-A | RQ3, A2 |
| Model | `SIMULATORS/model/architecture/hfl_mm_model.py`: `FeatureEncoder` (76), `LateFusionHead` (109), `HFLMMHC` (135), `freeze_encoders` (217) | Two encoders + fusion head, GroupNorm only | (x_A, x_B) → logits | §IV-A | A3 |
| **Patient-level DP** | `SIMULATORS/model/privacy/patient_dp.py`: `patient_level_dp_train` (274) | Poisson-sample patients, sum, clip, one noise draw, expected-batch divisor | model, patient groups, σ, C → updated model, ε | §IV-B, Alg. 1 | Theorem 1 |
| Per-client σ | `patient_dp.py`: `patient_level_noise_multipliers_per_client` (178), `..._multidevice` (123) | Bisection on accountant ε | sizes, B, steps, ε, δ → σ_k | Eq. (sigma) | O2a |
| Accountant | `patient_dp.py`: `PatientPrivacyAccountant` (228), `_new_accountant` (212) | Opacus RDP / PRV, one per client | steps → ε | §IV-C | O2a |
| Record-level DP | `SIMULATORS/model/privacy/dp_engine.py`; `hfl_trainer.py`: `local_dp_train` (286) | Opacus per-sample DP-SGD | — | record arms | cost of the unit, WEAR |
| SADP (not used in paper) | `SIMULATORS/model/privacy/sadp_engine.py` | Sensitivity-adaptive DP (blocked with patient unit, `hfl_trainer.py:529`) | — | — | none |
| Trainer / orchestration | `SIMULATORS/model/training/hfl_trainer.py`: `train_hfl_mm_hc` (428), CLI (~1260-1400) | Rounds, edges, clients, DP, compression, conformal, logging | args → `run.csv`, `run_final.json`, `run_test.json`, `privacy_total_*.json`, `run_metadata_*.json` | §IV | all |
| Edge aggregation | `hfl_trainer.py`: `edge_fedavg` (412), call (950-956); weights (873-881) | Weighted FedAvg with public weights | client states → edge state | Eq. (agg) | A2 |
| Cloud aggregation | `hfl_trainer.py` (968-991) | Weighted FedAvg over edges | edge states → global | Eq. (agg) | — |
| Compression | `SIMULATORS/model/utils/compression.py`: `GradientCompressor` (12), `compress` (24), `decompress` (114), `reset_error_feedback` (164); instantiated once `hfl_trainer.py:498` | Top-k, 8-bit, error feedback (**shared residual**, see audit I-1) | Δ → payload | Eq. (quant) | O1 |
| Conformal | `SIMULATORS/model/utils/fedconform_hc.py`: `LocalConformCalibrator` (44), `_dp_quantile` (96); call `hfl_trainer.py:905-919`; budget `:1115-1147` | Exponential-mechanism quantile on validation split | scores → q̃ | §VI-B | negative result |
| Baselines | `SIMULATORS/model/training/lit_baselines.py`: `hedfl_select` (49), `fl2dp_local_train` (92), `fl2dp_shuffle` (161) | HED-FL and FL2DP re-implementations | — | §V, §VI | baselines |
| Uplink measurement | `SIMULATORS/scripts/measure_uplink.py`: `measure` (82) | Measured payload bytes | model, compressor → JSON | §VI-A | O1 |
| Latency | `SIMULATORS/model/deploy/onnx_exporter.py` (79), `inference_bench.py`: `benchmark_onnx` (121) | ONNX export and P95 timing | checkpoint → latency CSV | §VI-A | O3a |
| Network sim | `SIMULATORS/ns3/hfl-scenarios/`, `SIMULATORS/scripts/ns3_phase5_integration.py`, `run_edge_scaling.sh` | ns-3 packet-level rounds | topology, payload → `results/ns3/` | §VI-A | O1b, O3b |
| Energy sim | `SIMULATORS/cloudsim-plus/hfl-simulation/src/main/java/hfl/HFLCloudSimulation.java` | CloudSim Plus energy per tier | config → `results/cloudsim/` | §VI-A | O4 |
| Objective scoring | `SIMULATORS/scripts/check_objectives.py`: `collect` (113), `verdict` (379) | Interval-rule verdicts | result files → `objectives_*.json` | §VI-A | O1–O4 |
| Paired statistics | `SIMULATORS/scripts/o2b_paired_summary.py`: `paired` (25); `run_statistics.py`: `mean_ci` (52), `paired_test` (70) | Paired t intervals | per-seed metrics → `o2b_paired.json` | §V-E | O2b |
| k-scaling | `SIMULATORS/scripts/k_scaling.py`: `build_k_partition` (78); `klaw_theory_check.py`: `fit_A` (39) | Build k-capped partitions; fit A(1−1/k) | → `k_scaling_*.csv`, `klaw_theory_check.json` | §VI-C | RQ2 |
| Recipe sweep | `SIMULATORS/model/training/epsilon_sweep.py`; `scripts/run_b467_multiseed.py` | full / full_pre / head arms over ε | → `epsilon_sweep*.csv` | §VI-D | RQ3 |
| Edge-level sampling | `SIMULATORS/model/training/hfl_trainer.py` (`--sampling edge`); `scripts/run_edge_sampling_eicu.sh`; `scripts/edge_sampling_summary.py`; `scripts/eicu_hospital_analysis.py <arm>` | One Poisson sample and noise draw per edge step; driver re-runs the eICU private arms; summary and size-quarter breakdown | headline argv → `o2b_system/*_edge/`, `edge_sampling_summary.json` | §IV-C, §VI-B | O2b, O1 |
| LiRA audit | `SIMULATORS/scripts/lira_attack.py`: `build_shadow_splits` (219), `lira_scores` (444), `tpr_at_fpr` (519); `mia_difficulty_floor.py` | Patient-level offline/online LiRA with difficulty floor | shadows → `lira_*.csv` | §IV-E, §VI-G | audit |
| Regression tests | `SIMULATORS/tests/test_regression.py` (R1–R12, 17 checks) | Guard past silent bugs | dataset → PASS/FAIL | — | implementation (tested 2026-12-11: 17/17 × 3 datasets) |
| Paper validation | `PLDP/validate_paper.py` | Build, figures, numbers, verdicts | repo → PASS/FAIL (120 checks) | all | manuscript ↔ results |
| Figures | `paper/figures/fig*.py`, `make_method_figures.py`, style `_figstyle.py` | Every figure from result files | results → PDF/PNG | all figures | — |

## 3. Data flow through the code

```
preprocess_<ds>.py ─► data/processed/<ds>/ (git-ignored arrays)
make_*_partition*.py ─► data/processed/partitions/<variant>/device_NN_{train,val,test}.npy + partition_meta.json
pretrain_encoders.py ─► checkpoints/pretrained_encoders_<ds>.pt
hfl_trainer.py ─► results/phase5/<experiment>/<arm>_s<seed>/{run.csv, run_final.json, run_test.json, privacy_total_*.json, run_metadata_*.json}
o2b_paired_summary.py / lit_baselines_summary.py / klaw_theory_check.py ─► *_paired.json, klaw_theory_check.json
check_objectives.py ─► objectives_<ds>.json
paper/figures/*.py ─► paper/figures/*.pdf ─(copied)─► PLDP/figures/
PLDP/validate_paper.py ─► PASS/FAIL
```

## 4. Notes for code reviewers

- `run_metadata_*.json` records `argv`, git commit and a **dirty** flag; all three
  headline runs record `dirty: True` (commits `84c6528`, `32ebe3f`, `a01cf5c`),
  so the exact code is not recoverable from git alone.
- `SIMULATORS/data/loaders/preprocess_eicu.py.orig` is an untracked
  backup next to the real script; not used.
- `inference_bench.py:25` (`simulate_preprocessing`) still refers to ECG/CXR
  shapes from the removed legacy "healthcare" dataset; the benchmark itself
  reads model I/O shapes from the ONNX session (`:73`).
- The docstring of `patient_dp.py:55` says "the same RDP accountant"; the
  headline runs use PRV (`--accountant prv`). Docstring `:192-194` quotes
  σ = 35.1 / 11.7 from an earlier configuration, not the final 29.3 / 13.8.
