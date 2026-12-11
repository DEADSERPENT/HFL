# Claim → Experiment Matrix

Scientific claims, the experiment that supports each, and the evidence status.
"Number checked" = recomputed from the file by `PLDP/validate_paper.py` (2026-12-11).

| # | Claim (manuscript) | Experiment / arm | Result file(s) under `SIMULATORS/results/` | Evidence status | Scope qualifier that must stay attached |
|---|---|---|---|---|---|
| CE1 | Patient-level guarantee costs no utility on VitalDB (AUROC 0.832 vs 0.820) | O2b, `vitaldb_person`, 5 seeds | `phase5/o2b_system/vitaldb_person/o2b_paired.json` | VERIFIED (number checked) | Person-level partition; oracle encoders (A2 violated) |
| CE2 | eICU cost 3.1 AUROC points [1.55, 4.65], inconclusive | O2b, `eicu_a1` | `phase5/o2b_system/eicu_a1/o2b_paired.json` | VERIFIED (number checked) | Training transcript; A1 partition |
| CE3 | eICU end-to-end cost 3.9 [2.60, 5.17], missed | O2b, `eicu_a1_poolnorm` | `phase5/o2b_system/eicu_a1_poolnorm/o2b_paired.json` | VERIFIED (number checked) | Pool-fitted constants, disjoint encoders |
| CE4 | Uplink −90.8 to −96.1 % | O1 | `phase5/objectives_*.json`, `uplink_measured_*.json` | VERIFIED (number checked) | Measured payload |
| CE5 | Energy −72.3 to −79.6 % | O4 | `phase5/objectives_*.json`, `cloudsim/cloudsim_results_*.csv` | VERIFIED (number checked) | **Modeled** (CloudSim) |
| CE6 | P95 latency ≤ 2.3 ms | O3a | `phase5/latency_bench/latency_*_fp32.csv` | VERIFIED (number checked) | Workstation CPU, FP32 ONNX |
| CE7 | eICU delivery 97.83 % at 2 edges, met from 8 | O3b, edge scaling | `ns3/edge_scaling/` | PARTIALLY VERIFIED (2-edge value checked; scaling curve from summary) | ns-3 simulation |
| CE8 | WEAR loss 1.97 pp, inconclusive | O2b WEAR | `phase5/objectives_wear.json` | VERIFIED (number checked) | Record-level guarantee |
| CE9 | Patient-unit cost follows A(1 − 1/k), A = 0.1015 | k-scaling VitalDB, 3 seeds | `phase5/k_scaling/klaw_theory_check.json` | VERIFIED (number checked) | **Empirical** fit; not proved; 3 seeds |
| CE10 | eICU reproduces shape at ~1/9 magnitude | k-scaling eICU vs registered forecast | `klaw_theory_check.json`, `document/01_planning/PREREGISTRATION_EICU.md` | PARTIALLY VERIFIED | No eICU gap resolved; forecast registered in-repo |
| CE11 | Pretrained init, not head-only noise, drives robustness (+0.199 at ε = 0.5) | Recipe sweep B4/B7/B6, 3 seeds | `phase5/epsilon_sweep/vitaldb/epsilon_sweep.csv` | VERIFIED (number checked) | VitalDB, WEAR; 3 seeds |
| CE12 | Record-level training above its floor (0.576 vs 0.511), patient-level at it (0.503 vs 0.508) | LiRA, 16 shadows | `phase5/lira/vitaldb_person/*.csv` | VERIFIED (numbers checked) | VitalDB only; audit budget ε = 1.0 + 0.5; bounds attacks only |
| CE13 | 2.2–4.0× less uplink than baselines; leaks less (VitalDB) | HED-FL, FL2DP | `phase5/baselines_lit/*/lit_paired.json` | VERIFIED (numbers checked) | Re-implementations; FL2DP VitalDB only |
| CE14 | Trades accuracy against HED-FL on eICU (0.794 vs 0.825) | HED-FL eICU | `phase5/baselines_lit/eicu/lit_paired.json` | VERIFIED (number checked) | eICU source partition |
| CE15 | Titrating the dominant stream gives +0.0291 fusion gain, all 5 seeds | F-A1 | `phase5/fusbal_test_n0.4.json` | VERIFIED (number and per-seed sign checked) | The JSON's automatic verdict field disagrees in wording (Q-S3) |
| CE16 | Guarantee holds end to end on eICU | Configuration + Theorem 1 | argv in `run_metadata_*.json`; `public_split_meta.json` | PARTIALLY VERIFIED | Requires A1–A3; proof reviewed informally |
| CE17 | ε_train = 0.9 per client | Accountant output + independent recomputation | `privacy_total_*.json`; RESULTS_FINAL §8b/§8c | PARTIALLY VERIFIED | Recomputation by an earlier session |
| CE18 | Hierarchy costs ~0.005 AUROC | Ablation C1, 3 seeds | `phase6/vitaldb/ablation_*` (per RESULTS_FINAL §6) | PARTIALLY VERIFIED | Unresolved (CI spans 0); record-level DP, case-level |
| CE19 | Private conformal threshold fails coverage | Conformal evaluation | manuscript §VI-B; `phase5/coverage_*.json` (written by `scripts/conformal_coverage_eval.py:74`) | UNVERIFIED here | Reported as a negative result |
