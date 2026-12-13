# 05 — Experimental Results

> All values are copied from result files, not re-derived. Paths are relative to
> `SIMULATORS/results/`. Costs are *non-private minus private*, paired by seed,
> 95 % Student-t intervals, unless stated. Seeds 42–46 (five) unless stated.
> **Verified** below means: `PLDP/validate_paper.py` recomputed the value from
> the named file and found it in the manuscript (run 2026-12-11, 120/120 pass).
> It does not mean the experiment itself was re-run.

## 1. System objectives (O1–O4)

Source: `phase5/objectives_{vitaldb,wear,eicu}.json` (scored by
`scripts/check_objectives.py`, interval rule at `:379`).

| Objective | VitalDB | WEAR | eICU | Target | Verdict |
|---|---|---|---|---|---|
| O1 uplink reduction | 90.8 % | 96.1 % | 92.3 % | ≥ 50 % | met (all) — verified |
| O1b round-latency reduction (ns-3) | 16.9 % | 21.7 % | 33.4 % | > 0 % | met |
| O2a training budget ε | 0.900 (+0.1 conf.) | 0.766 record-level (+0.2 conf.) | 0.900 (+0.1 conf.) | ≤ 1 | met |
| O2b utility loss | −1.18 AUROC pts (private better) | 1.97 pp acc. [1.76, 2.17] | 3.10 AUROC pts [1.55, 4.65] | ≤ 2 | met / **inconclusive** / **inconclusive** — verified |
| O3a P95 inference latency (workstation CPU, FP32 ONNX) | 2.30 ms | 0.75 ms | 0.24 ms | < 100 ms | met — verified |
| O3b update delivery (2 edges) | 100.00 % | 99.94 % | **97.83 %** | > 99 % | **eICU fails**; met from 8 edges |
| O4 energy saving per round (CloudSim model) | 72.3 % | 76.8 % | 79.6 % | ≥ 20 % | met — verified |

**eICU delivery.** 187 clients share two edges' wireless medium, causing
contention. Centralized training is worse (95.11 %). Increasing edges to 8
meets the target in every round; 16 edges give 99.94 % (`ns3/edge_scaling/`,
`scripts/edge_scaling_summary.py`). Implication: the two-edge topology used for
the privacy experiments is not a deployable eICU topology; the delivery result
does not affect the privacy or utility results, which are computed without
packet loss.

## 2. Cost of the patient-level guarantee (O2b)

Source: `phase5/o2b_system/<arm>/o2b_paired.json` (metric `macro_auc`).

| Arm | Private | Non-private | AUROC cost [CI] | p | Note |
|---|---|---|---|---|---|
| VitalDB person-level (headline) | 0.8318 | 0.8200 | −1.18 [−1.63, −0.73] | 0.002 | verified |
| VitalDB case-level, oracle encoders | 0.8395 | 0.8304 | −0.90 [−1.82, +0.02] | 0.053 | historical |
| VitalDB case-level, disjoint encoders (F2) | 0.8237 | 0.8252 | +0.14 [−0.33, +0.62] | 0.447 | |
| eICU A1, training transcript | 0.7929 | 0.8239 | 3.10 [1.55, 4.65] | 0.005 | **inconclusive**; verified |
| eICU A1, end to end (pool-fitted) | 0.7820 | 0.8208 | 3.88 [2.60, 5.17] | 0.001 | **missed**; verified |
| eICU A1, transcript, **edge-level sampling** | 0.8218 | 0.8239 | 0.21 [0.09, 0.32] | 0.007 | **met**; 2,322× uplink; secure aggregation assumed (2026-12-13) |
| eICU A1, end to end, **edge-level sampling** | 0.8173 | 0.8208 | 0.35 [0.08, 0.61] | 0.022 | **met**; same caveats |
| eICU source partition, transcript | 0.7936 | 0.8245 | 3.09 [1.37, 4.81] | 0.008 | historical |
| eICU source partition, end to end | 0.7819 | 0.8209 | 3.91 [2.40, 5.42] | 0.002 | historical |

AUPRC costs: eICU A1 1.84 [1.60, 2.08]; end to end 2.31 [1.42, 3.21]; VitalDB
person −3.47 [−6.33, −0.61]. Balanced accuracy: eICU A1 0.33 [−0.22, +0.88];
end to end 2.80 [2.52, 3.08] (**missed**). WEAR: accuracy loss 1.97 pp
[1.76, 2.17], record-level, **inconclusive**.

At the default 0.5 threshold the private model predicts the majority class on
every VitalDB seed and four of five eICU seeds, so accuracy measures the
threshold; AUROC is the pre-declared primary measure.

Where the eICU cost falls (2026-12-12, `phase5/checkpoint_analyses/eicu_hospital_analysis.json`,
driver `SIMULATORS/scripts/eicu_hospital_analysis.py`, inference only): on test patients of the
smallest quarter of hospitals (12–120 persons) the cost is 10.2 [4.2, 16.7] AUROC points, against
0.5 [−2.6, +3.5], 3.8 [1.6, 6.2] and 2.9 [1.5, 4.5]. Their noise share in the global model is
0.2 % (weight 3.5 %); the largest quarter's is 90 % (weight 64 %); the 23 q_k = 1 hospitals
contribute 0.1 %. The earlier explanation "the smallest hospitals set the cost through their noise"
is therefore corrected: the cost falls on their patients, not through their noise.

Edge-level sampling (2026-12-13; `--sampling edge` in `hfl_trainer.py`, driver
`SIMULATORS/scripts/run_edge_sampling_eicu.sh`, summary `phase5/o2b_system/edge_sampling_summary.json`
from `scripts/edge_sampling_summary.py`). Each edge draws one Poisson sample over the union of its
hospitals' patients (q_e ≈ 0.002, σ_e = 1.38–1.43 vs. median σ_k 13.76), one noise draw per edge
step; only the sampling unit changes, ε_train = 0.9 unchanged, same non-private references.
AUROC cost 0.21 [0.09, 0.32] (transcript) and 0.35 [0.08, 0.61] (end to end): **met**. Private AUROC
+2.89 [1.23, 4.55] and +3.54 [2.10, 4.98] over per-client sampling, paired by seed. AUPRC cost
1.48 [0.29, 2.68] (spans) and 0.67 [−0.32, 1.66]; balanced accuracy 0.10 [−0.50, 0.70] and
0.58 [−0.35, 1.50]. Smallest-quarter cost 1.8 [−0.8, 4.1] (2.1 [−0.6, 4.9] end to end); no
quarter resolved, so changing the sampling unit removes the concentration. **Caveats:** requires
secure aggregation with distributed noise (assumed, not simulated; computational guarantee); every
client sends a dense head update per step, 1.2 TB per cloud round = 2,322× the per-client system,
888× centralized → misses O1. Not a deployable configuration as run.

## 3. Cost of the unit (record vs. patient, matched ε = 1, VitalDB, 5 seeds)

AUROC −0.0170 [−0.0269, −0.0071] (0.8423 → 0.8254); AUPRC −0.0582
[−0.0701, −0.0462]. Sampled units fall from 33,491 records to 4,221 persons.
Source: `phase5/o2b_system/vitaldb_person/` and RESULTS_FINAL §8a.

## 4. Scaling of the cost with records per individual (RQ2)

AUPRC gap (record arm − patient arm), three seeds. Source
`phase5/k_scaling/klaw_theory_check.json`, `phase5/k_scaling/*/k_scaling_*.csv`.

| k | VitalDB gap | eICU gap | eICU registered forecast |
|---|---|---|---|
| 1 | −0.0071 (control) | −0.0011 (control) | 0.0000 |
| 2 | +0.0486 | +0.0048 | 0.0515 |
| 4 | +0.0796 | +0.0081 | 0.0816 |
| 8 | +0.0872 | +0.0099 | 0.0876 |
| 16 | — | +0.0103 | 0.0878 |

VitalDB one-parameter fit A = 0.1015 (verified); fitted on k ≤ 4 it predicts
0.0904 at k = 8 vs 0.0872 observed. eICU: shape and saturation transfer,
**magnitude ≈ 1/9 of the forecast**, which was registered before the corpus
was built (`document/01_planning/PREREGISTRATION_EICU.md`). k = 32 not run
(unsound on eICU: 20 % cohort). AUROC moves in the same direction but is
unresolved at three seeds.

Clipping rule: count-normalized clipping does not recover the cost on eICU
(N2e **fails** its registered criterion: upper bound +0.0043 < +0.010) and
explains at most one eighth on VitalDB (`phase5/nd_clipnorm/`).

A matched-budget VitalDB grid (ε_train 0.8) **fails its own k = 1 control**:
gap +0.0398 (n = 3, p = 0.14, half-width 0.073) against a control anchor of
0.02 (`phase5/k_scaling/a2_matched_budget.json`, regenerated 2026-11-01; an
earlier version gave +0.0380). Reported in `PLDP/sections/results.tex:346`
and the matched-budget table there, and in `paper/sections/results_a2_budget.tex`.

## 5. Initialization vs. privatized subset (RQ3; three seeds)

Source `phase5/epsilon_sweep/{vitaldb,wear}/epsilon_sweep.csv` (figure data);
`phase5/epsilon_sweep_rigorous/` (summary table).

| ε | VitalDB init effect | VitalDB subset effect | WEAR init effect | WEAR subset effect |
|---|---|---|---|---|
| ∞ | +0.0129 | +0.0139 ± 0.0124 | +0.0021 | −0.0002 ± 0.0003 |
| 1 | +0.1841 | −0.0059 ± 0.0063 | +0.2827 | +0.0003 ± 0.0008 |
| 0.5 | **+0.1991** | −0.0042 ± 0.0043 | +0.3580 | +0.0013 ± 0.0088 |

Pretrained initialization carries the advantage at every budget; restricting
noise to the head changes AUROC by at most 0.006.

## 6. Multimodal fusion

VitalDB fused 0.8653 ± 0.0072 vs best single modality 0.8283 ± 0.0087 (+0.0370).
eICU natural +0.0020 (null); admission stream dominates (0.8221 vs 0.7068).
Pre-specified titration of the dominant stream to parity: +0.0291 ± 0.0211,
p = 0.019, positive on all five seeds (verified; `phase5/fusbal_test_n0.4.json`).
Note: that JSON's automatic `verdict` field says "within noise, not reportable"
(gain 2.1 × seed SD); the manuscript uses the pre-registered paired test. See
`evidence/unresolved_questions.md` Q-S3. WEAR is at ceiling and cannot test fusion.

## 7. Component ablation (VitalDB case-level, record-level DP, three seeds)

Only removing privacy is resolved (−0.0234 ± 0.0205 AUROC); removing the
hierarchy −0.0058 ± 0.0088; sparsification +0.0012; quantization +0.0001;
uplink 50 / 252 / 1260 / 403 MB as in figure `fig10_ablation_mia` (a).

## 8. Membership-inference audit (VitalDB person-level, 16 shadows, 600/600)

Source `phase5/lira/vitaldb_person/lira_vitaldb_person_*.csv` (verified).
Audit models use ε = 1.0 + 0.5, not the headline 0.9.

| Configuration | Seeds | Loss AUC | Offline LiRA AUC | Difficulty floor | LiRA margin |
|---|---|---|---|---|---|
| Control (no DP, positive control) | 3 | 0.556 | 0.605 [0.528, 0.681] | 0.553 | +0.052 |
| Record-level DP | 5 | 0.522 | 0.576 [0.557, 0.594] | 0.511 | +0.065 |
| Patient-level DP | 5 | 0.506 | 0.503 [0.475, 0.531] | 0.508 | −0.005 |
| HED-FL | 5 | 0.552 | 0.581 | 0.555 | +0.026 |
| FL2DP | 5 | 0.561 | 0.608 | 0.559 | +0.049 |

Record − patient offline LiRA +0.073 [0.054, 0.092] (p < 0.001).
**Negative / limited:** the predicted record-level attack AUC was 0.7; 0.576
was observed. On the earlier case-level partition the predicted difference
between units was **refuted** (no resolved record − patient difference). The
audit cannot resolve a 0.1 % FPR and does not establish absence of leakage.

## 9. Prior-art baselines (re-implemented; same trainer, data, encoders, seeds)

Source `phase5/baselines_lit/{vitaldb_person,eicu}/lit_paired.json` (verified).

| Corpus | System | ε | AUROC | Uplink MB | vs PP-HFM |
|---|---|---|---|---|---|
| VitalDB | PP-HFM | 0.9 | 0.8318 | 252 | — |
| VitalDB | HED-FL (hierarchy, no DP) | ∞ | 0.8262 | 560 (2.22×) | AUROC diff. unresolved (p = 0.10) |
| VitalDB | FL2DP | no finite bound | 0.8195 | 1008 (4.00×) | PP-HFM better, resolved |
| eICU | PP-HFM | 0.9 (source partition) | 0.7936 | 5235 | — |
| eICU | HED-FL | ∞ | 0.8252 | 12541 (2.40×) | **HED-FL better** by +0.0317 [0.0156, 0.0477] |

FL2DP was not run on eICU (≈ 2 GPU-days per seed); no eICU LiRA for baselines.

## 9a. Robustness from the saved checkpoints (2026-12-12, inference only)

Source `phase5/checkpoint_analyses/checkpoint_analyses.json`, driver
`SIMULATORS/scripts/checkpoint_analyses.py` (every checkpoint reproduced its
recorded AUROC before analysis; per-window predictions cached in the
git-ignored `SIMULATORS/data/processed/_pred_cache/`). In both papers'
robustness table; checked by `PLDP/validate_paper.py`.

| | VitalDB person | eICU A1 | eICU A1 end to end |
|---|---|---|---|
| Cost, seeds only | [−1.63, −0.73] | [1.55, 4.65] | [2.60, 5.17] |
| Cost, seeds + persons (2000 reps) | [−2.95, +0.49] | [1.84, 4.29] | [2.63, 5.29] |
| Cost, seeds + hospitals | — | [1.80, 4.43] | [2.73, 5.20] |
| Verdict | met (gain **not** resolved) | inconclusive | missed |
| Brier DP / no DP | 0.187 / 0.181 | 0.041 / 0.036 | 0.042 / 0.036 |
| Mean predicted risk DP / no DP (prevalence) | 0.001 / 0.136 (0.189) | 0.010 / 0.030 (0.042) | 0.002 / 0.022 (0.042) |
| Calibration slope DP / no DP | 0.84 / 0.16 | 1.07 / 0.75 | 1.23 / 0.67 |
| Reference AUROC, no DP | preop logistic regression 0.748 [0.707, 0.789] | APACHE alone 0.821 [0.807, 0.835] | — |

On eICU the non-private model does not exceed APACHE (+0.003 [−0.003, +0.009])
and the private model is below it (−0.028 [−0.036, −0.021]). On VitalDB the
private model exceeds the preoperative regression by +0.083 [0.046, 0.119].

## 10. Failed, inconclusive and refuted results (complete list)

| Result | Status |
|---|---|
| eICU O2b, training transcript 3.10 [1.55, 4.65] | inconclusive |
| eICU O2b, end to end 3.88 [2.60, 5.17]; balanced acc. 2.80 | missed |
| eICU edge-level sampling: uplink 2,322× per-client, 888× centralized | O1 missed by the variant; secure aggregation unsimulated |
| WEAR O2b 1.97 pp | inconclusive |
| eICU O3b at 2 edges 97.83 % | fails (met from 8 edges) |
| Private conformal threshold (per-client, ε_conf = 0.1) | fails coverage; reported as a negative result |
| eICU k-law magnitude | ≈ 1/9 of the registered forecast |
| Count-normalized clipping (N2e) | fails registered criterion |
| Matched-budget VitalDB k grid | fails its k = 1 control |
| Case-level audit: predicted large unit difference | refuted |
| LiRA record-level magnitude (0.7 predicted) | 0.576 observed |
| INT8 inference | rejected (P95 2.30 → 17.34 ms) |
| eICU fusion, natural | null (+0.0020) |
| eICU vs HED-FL accuracy | PP-HFM worse (price of the guarantee) |
| eICU private model vs APACHE score alone | private model 0.028 AUROC below a score that needs no training |
| VitalDB "private better than non-private" | not resolved once test patients are resampled |
| Calibration of private models | risk strongly underestimated; recalibration needed |

Seeds: 5 for privacy cost, baselines, audit (control 3); 3 for scaling grids,
recipe sweep, ablation. Seed counts were fixed before each comparison.
