# Experiment Inventory

Experiments behind the manuscript. Paths under `SIMULATORS/results/`.
"Seeds" = seeds actually present in the summary file.

| ID | Experiment | Corpus / partition | Arms | Seeds | Driver | Output | In manuscript |
|---|---|---|---|---|---|---|---|
| E1 | System objectives (O1–O4) | VitalDB, WEAR, eICU (source) | PP-HFM, hierarchy only, centralized | — | `scripts/run_dpfix_stageA.sh`, `check_objectives.py` | `phase5/objectives_*.json`, `ns3/`, `cloudsim/`, `phase5/latency_bench/` | §VI-A |
| E2 | Edge scaling (delivery) | eICU | 2–16 edges | — | `scripts/run_edge_scaling.sh`, `edge_scaling_summary.py` | `ns3/edge_scaling/` | §VI-A |
| E3 | Privacy cost O2b | VitalDB person | DP vs no-DP | 42–46 | `scripts/run_person_vitaldb.sh` | `phase5/o2b_system/vitaldb_person/` | §VI-B |
| E4 | Privacy cost O2b | eICU A1 (transcript) | DP vs no-DP | 42–46 | `scripts/run_a1_eicu.sh` | `phase5/o2b_system/eicu_a1/` | §VI-B |
| E5 | Privacy cost O2b, end to end | eICU A1, pool-fitted | DP vs no-DP | 42–46 | `run_a1_eicu.sh` / `run_dpfix_poolnorm.sh` | `phase5/o2b_system/eicu_a1_poolnorm/` | §VI-B |
| E6 | Historical O2b arms | VitalDB case, eICU source, F2 disjoint | DP vs no-DP | 42–46 | `run_dpfix_stageF.sh`, `run_dpfix_stageF2.sh` | `phase5/o2b_system/{vitaldb,eicu,eicu_poolnorm,vitaldb_disjoint}/` | §VI-B (secondary) |
| E7 | Cost of the unit | VitalDB person, ε = 1 | record vs patient | 42–46 | stage F / person rerun | RESULTS_FINAL §8a | §VI-B |
| E8 | k-scaling | VitalDB case; eICU source | record vs patient, k ∈ {1,2,4,8(,16)} | 42–44 | `scripts/k_scaling.py`, `run_eicu_kscaling.py` | `phase5/k_scaling/` | §VI-C |
| E9 | Matched-budget k grid | VitalDB, ε_train 0.8 | record vs patient | 42–44 | `analyze_k_matched.py` | `phase5/k_scaling/a2_matched_budget.json` | §VI-C |
| E10 | Clipping rule (N-D) | VitalDB, eICU | none / k / sqrt_k | 3 | `scripts/run_nd_clipnorm.py` | `phase5/nd_clipnorm/` | §VI-C |
| E11 | Recipe: init vs subset | VitalDB, WEAR | full / full_pre / head over ε | 3 | `model/training/epsilon_sweep.py`, `run_b467_multiseed.py` | `phase5/epsilon_sweep*/` | §VI-D |
| E12 | Fusion and modality ablation | all | A / B / both | 5 | `scripts/modality_ablation.py` | `phase5/ablation_*.json` | §VI-E |
| E13 | Fusion balance (F-A1) | eICU | titrated stream | 42–46 | `scripts/run_fusion_balance.sh` | `phase5/fusbal_*.json` | §VI-E |
| E14 | Component ablation | VitalDB case, record-level DP | −C1…−C4, +C6 | 3 | `scripts/component_ablation.py` | `phase6/vitaldb/ablation_*` | §VI-F |
| E15 | LiRA audit | VitalDB person | control, record DP, patient DP, HED-FL, FL2DP | 3 / 5 | `scripts/run_dpfix_lira.sh`, `lira_attack.py` | `phase5/lira/vitaldb_person/` | §VI-G |
| E16 | Baselines | VitalDB person, eICU source | HED-FL, FL2DP (VitalDB only) | 42–46 | `scripts/run_lit_baselines.sh` | `phase5/baselines_lit/` | §VI-H |
| E17 | Conformal coverage | VitalDB, eICU | private vs non-private threshold | 5 | `scripts/conformal_coverage_eval.py` | `phase5/coverage_<dataset><tag>_<arm>.json` | §VI-B (negative) |
| E18 | Disjoint encoders | VitalDB case | oracle vs disjoint | 42–46 | `run_dpfix_stageF2.sh` | `phase5/o2b_system/vitaldb_disjoint/` | §VI-B |
| E19 | Standardization sensitivity | eICU | training vs pool constants | — | `scripts/standardization_sensitivity.py` | — | §IV (ledger: ≤ 0.0017 SD) |

Archived, **not to be quoted**: everything in `_archive_pre_dpfix_20261022/`
(produced before the 2026-10-22 divisor fix).

Driver names come from `RESULTS_FINAL.md` and the scripts folder; which
driver produced which file was not re-traced line by line for this package
(status PARTIALLY VERIFIED).
