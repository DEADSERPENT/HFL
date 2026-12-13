# Key Numbers — One-Page Cheat Sheet

Print this page and keep it beside you while presenting. All values are from the final manuscript.

## Setup
| Item | Value |
|---|---|
| Privacy budget | Training patients: ε = 0.9, δ = 10⁻⁵. Conformal release: ε_conf = 0.1 on validation patients only — a different population, **never added** |
| Independent recheck | PLD ε ∈ [0.880, 0.900]; Rényi 0.974 |
| Clip C; patients per step B | 1; 64 |
| Rounds | 10 cloud × 5 edge; 2 edges (2–16 in scaling test) |
| Update encoding | top-20 %, 8-bit, error feedback |
| Model | 1,864,227 params; head 559,874 (30 %) privatized |
| Seeds | 5 paired (3 for grids); 16 LiRA shadows |

## Datasets
| | VitalDB | WEAR | eICU |
|---|---|---|---|
| Clients | 9 specialties | 22 participants | 187 hospitals |
| Individuals | 5,974 | 22 | 132,736 |
| Records/individual | 7.9 | ≈ 1,750 | 28.5 |
| Task | ICU admission | 18 activities | mortality |
| Prevalence | 18.84 % | — | 4.22 % |

## System Objectives
| | VitalDB | WEAR | eICU | Target |
|---|---|---|---|---|
| Uplink reduction | 90.8 % | 96.1 % | 92.3 % | ≥ 50 % ✅ |
| Round latency cut | 16.9 % | 21.7 % | 33.4 % | > 0 ✅ |
| ε | 0.900 | 0.766 (record) | 0.900 | ≤ 1 ✅ |
| Utility loss (pts) | −1.18 ✅ | 1.97 pp ⚠ | 3.10 ⚠ | ≤ 2 |
| P95 inference | 2.30 ms | 0.75 ms | 0.24 ms | < 100 ms ✅ |
| Delivery | 100.00 % | 99.94 % | 97.83 % ❌ (met ≥ 8 edges) | > 99 % |
| Energy saving | 72.3 % | 76.8 % | 79.6 % | ≥ 20 % ✅ |

⚠ = inconclusive (interval spans target) · ❌ = not met

## Privacy Cost (RQ1)
- VitalDB (person-level): 0.8200 → **0.8318** AUROC; cost −1.18 [−1.63, −0.73], p = 0.002 — say "not worse"; with test patients resampled [−2.95, +0.49]
- eICU transcript: 0.8239 → 0.7929; cost **3.10 [1.55, 4.65]**
- eICU end to end: **3.88 [2.60, 5.17]**
- Cost of the unit (record → patient, VitalDB, ε = 1): AUROC −0.0170; AUPRC −0.0582
- Per-client σ_k: eICU 4.85–29.34 (median 13.76); VitalDB 6.34–15.56
- Disjoint vs oracle encoders: −1.57 AUROC points
- End to end (formally): **only eICU** with disjoint encoders and pool-fitted constants

## Robustness (inference on saved models, no retraining)
| | VitalDB | eICU | eICU end to end |
|---|---|---|---|
| Cost, seeds only | [−1.63, −0.73] | [1.55, 4.65] | [2.60, 5.17] |
| + test patients | [−2.95, +0.49] | [1.84, 4.29] | [2.63, 5.29] |
| + test hospitals | — | [1.80, 4.43] | [2.73, 5.20] |
| Verdict | met | inconclusive | missed |
| Brier, private / non-private | 0.187 / 0.181 | 0.041 / 0.036 | 0.042 / 0.036 |
| Mean predicted risk, private / non-private (true rate) | 0.001 / 0.136 (0.189) | 0.010 / 0.030 (0.042) | 0.002 / 0.022 (0.042) |
| Calibration slope, private / non-private | 0.84 / 0.16 | 1.07 / 0.75 | 1.23 / 0.67 |
- Reference scores (no privacy): VitalDB preoperative regression **0.748** (private model +0.083, resolved);
  eICU **APACHE alone 0.821** (non-private model +0.003, not resolved; private model −0.028, resolved)
- Private models rank well but under-predict risk → need recalibration
- **Where the eICU cost falls** (test patients by hospital-size quarter): smallest (12–120 persons)
  **10.2 [4.2, 16.7]** · then 0.5 [−2.6, +3.5] · 3.8 [1.6, 6.2] · 2.9 [1.5, 4.5]
- Noise share in the global model: smallest quarter **0.2 %** (weight 3.5 %); largest **90 %** (weight 64 %);
  23 hospitals with q = 1 contribute 0.1 %
- **Edge-level sampling** (one Poisson sample per edge over all its hospitals' patients, one noise draw
  per edge step; needs secure aggregation — **assumed, not simulated**): σ_e = 1.38–1.43 (vs median σ_k 13.76)
  - AUROC cost **0.21 [0.09, 0.32]** transcript, **0.35 [0.08, 0.61]** end to end → **meets ≤ 2** (same ε = 0.9)
  - Private AUROC +2.89 [1.23, 4.55] / +3.54 [2.10, 4.98] vs per-client sampling, paired by seed
  - AUPRC cost 1.48 [0.29, 2.68] (spans) / 0.67 [−0.32, 1.66]; balanced acc. 0.10 / 0.58 (met)
  - Smallest quarter: 10.2 → **1.8 [−0.8, 4.1]** (2.1 end to end); no quarter resolved
  - Price: **1.2 TB uplink per cloud round = 2,322× the per-client system, 888× centralized → misses O1**

## Initialization vs Subset (RQ3) — oracle encoders
- Init effect at ε = 0.5: **+0.199** (VitalDB), **+0.358** (WEAR)
- Subset effect: −0.006 to −0.0025 (VitalDB), ≤ 0.0013 (WEAR) — not resolved
- Random-init private model loses 0.19 AUROC; pretrained loses 0.004

## k-Law (RQ2), AUPRC gap record − patient
| k | 1 | 2 | 4 | 8 | 16 |
|---|---|---|---|---|---|
| VitalDB | −0.0071 | +0.0486 | +0.0796 | +0.0872 | — |
| eICU | −0.0011 | +0.0048 | +0.0081 | +0.0099 | +0.0103 |
| Forecast | 0 | 0.0515 | 0.0816 | 0.0876 | 0.0878 |
- Fit A = 0.1015, RMSE 0.0119; k ≤ 4 fit predicts 0.0904 at k = 8 (obs. 0.0872)
- eICU: shape transfers, magnitude ≈ 1/9
- Matched-budget VitalDB grid fails the k = 1 control: +0.0398
- A(1 − 1/k) = the pattern of sum-then-clip under standard private-ERM rates (Levy 2021, Ghazi 2023), not a new law

## Fusion
- VitalDB: +0.0370 AUROC (0.8653 vs 0.8283), +0.0671 AUPRC
- eICU natural: +0.0037 (no gain); at parity: **+0.0291**, 5/5 seeds, t-test p = 0.019, signed-rank p = 0.0625
- WEAR: single modality 0.9976 — no headroom

## Ablation (VitalDB)
- Full 0.8541 AUROC, 252 MB · no hierarchy −0.0058 · no privacy **−0.0234** · no sparsification +0.0012 (1260 MB) · no quantization +0.0001 (403 MB)

## Membership-Inference Audit (VitalDB, person-level)
| | Loss AUC | LiRA AUC | Floor |
|---|---|---|---|
| No DP (control) | 0.556 | 0.605 [0.528, 0.681] | 0.553 |
| Record-level DP | 0.522 | **0.576** | 0.511 |
| Patient-level DP | 0.506 | **0.503** | 0.508 |
- Record − patient (LiRA): +0.073 [0.054, 0.092], p < 0.001
- Positive control's offline interval touches its floor; online LiRA 0.597 [0.586, 0.609] is clearly above

## Prior Systems
| | ε | AUROC | Uplink MB | LiRA (margin) |
|---|---|---|---|---|
| PP-HFM (VitalDB) | 0.90 | 0.8318 | 252 | 0.503 (−0.005) |
| HED-FL (VitalDB) | ∞ | 0.8262 | 560 | 0.581 (+0.026) |
| FL2DP (VitalDB) | — | 0.8195 | 1008 | 0.608 (+0.049) |
| PP-HFM (eICU) | 0.90 | 0.7936 | 5235 | — |
| HED-FL (eICU) | ∞ | 0.8252 | 12541 | — |
- 2.2–4.0× less uplink · VitalDB AUROC vs HED-FL not resolved (p = 0.10)

## Group Privacy
- ε = 1 per record → ε ≈ 8, δ ≈ 0.09 at the mean patient (8 records); at the largest (64 records) ε = 64, δ > 1: no bound

## Latency (VitalDB)
- Preprocess 0.110 · forward 2.165 · post 0.008 → **P95 2.299 ms**; 8-bit graph P95 17.34 ms (rejected)
- Round latency: VitalDB 90.5 → 75.2 ms · WEAR 104.5 → 81.8 · eICU 261.4 → 174.1
