# Metrics Dictionary

| Metric | Definition | Where computed | Notes |
|---|---|---|---|
| AUROC (`macro_auc`) | Area under the ROC curve on the test split; macro over classes for multi-class | `hfl_trainer.py:125` (`_compute_metrics`) | Primary utility measure for O2b on clinical corpora |
| AUPRC | Area under the precision–recall curve | same | Primary for the k-law (pre-declared); sensitive to prevalence (VitalDB 18.8 %, eICU 4.2 %) |
| Accuracy / balanced accuracy | At threshold 0.5 (and validation-selected threshold) | same; `_threshold_metrics` `:227` | At 0.5 the private model predicts the majority class on most seeds; accuracy then measures the threshold |
| Utility cost (points) | 100 × (non-private − private), paired by seed | `o2b_paired_summary.py:25` | Negative = private better |
| 95 % CI | Student-t over per-seed paired differences | `o2b_paired_summary.py`, `run_statistics.py:52` | n = 5 typically |
| O2b verdict | PASS if CI upper ≤ 2; FAIL if CI lower > 2; else INCONCLUSIVE | `check_objectives.py:379` | Interval rule, pre-specified |
| ε_train | Accountant ε at δ = 1e-5 per client (max over clients) | `PatientPrivacyAccountant.epsilon` `patient_dp.py:250` | PRV for headline runs |
| ε_conf | Conformal release budget, basic composition | `hfl_trainer.py:1115-1122` | Validation population |
| σ_k | Per-client noise multiplier | `patient_dp.py:178` | Public function of declared sizes |
| Uplink (MB) | Measured payload: int32 indices + uint8 values + 8 B header per tensor | `hfl_trainer.py:853-864`; `measure_uplink.py` | Head only under frozen encoders |
| Uplink reduction (O1) | 1 − PP-HFM / centralized payload | `check_objectives.py` | |
| Round latency (O1b) | ns-3 end-to-end round time | `ns3/ns3_results_*.csv` | Compute terms analytical; do not quote absolute values |
| Update delivery (O3b) | Fraction of client updates delivered per round | ns-3 | 2 edges by default |
| P95 inference latency (O3a) | 95th percentile over 1000 FP32 ONNX runs, workstation CPU | `inference_bench.py:121` | Not edge hardware |
| Energy per round (O4) | CloudSim Plus modeled energy, all tiers | `cloudsim/cloudsim_results_*.csv` | Modeled |
| k-law gap | AUPRC(record arm) − AUPRC(patient arm), paired by (k, seed) | `klaw_theory_check.py`; `fig03_klaw.py` | |
| A | One-parameter fit of gap = A(1 − 1/k) | `klaw_theory_check.py:39` | |
| Attack AUC (loss / LiRA offline / online) | ROC AUC of membership scores over 600 members / 600 non-members | `lira_attack.py:155` | |
| Difficulty floor | Attack AUC achievable from per-patient difficulty alone | `mia_difficulty_floor.py` | Margin = attack − floor |
| TPR at low FPR | True-positive rate at 1 % / 0.1 % FPR | `lira_attack.py:519` | 0.1 % unresolvable with 16 shadows |
| Fusion gain | AUROC(both) − max(AUROC(A), AUROC(B)) | `fusbal_test_n0.4.json`, `ablation_*.json` | |
