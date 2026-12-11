# Audit B/C — Implementation (Federated Learning and Medical AI)

Date: 2026-12-11.

## I-1 Error-feedback residual shared across clients — INCONSISTENT (major)

**Manuscript.** "…with the suppressed residual accumulated locally and added to
the next update" (`PLDP/sections/method.tex:204`); proof: "Sparsification with
a local residual…" (`:266`); figure 1: "residual e_k kept locally". Same in
`paper/sections/method.tex:468, 783`.

**Code.**
- One `GradientCompressor` for the whole run: `SIMULATORS/model/training/hfl_trainer.py:498`.
- Its residual buffer `_error_feedback` is a dict keyed by **parameter name**
  only: `SIMULATORS/model/utils/compression.py:22, 44-48, 69-73`.
- Clients are processed sequentially inside each edge round and across edges;
  each call to `compressor.compress(delta_params)` (`hfl_trainer.py:852`) adds
  the residual left by the *previous client* and stores its own residual for
  the *next client*.
- Cleared once per cloud round: `hfl_trainer.py:992`.

**Consequence.** Within a cloud round, coordinates suppressed by client k are
transmitted inside client k+1's update (possibly a client at another edge),
and are averaged with client k+1's weight. This is not per-client error feedback.

**Privacy.** Not weakened (derivation, not machine-checked): the residual is a
deterministic function of client k's privatized update, which the accountant
already covers, so its later transmission is post-processing. The patient's
guarantee still depends only on client k's mechanism.

**Utility/uplink.** All reported utility numbers were produced with this
behavior. Whether per-client residuals would change them is unknown
(UNVERIFIED). Uplink bytes are unaffected in count (k coordinates per tensor).

**Options (authors' decision; not executed):** (a) change the manuscript to
describe the shared residual; (b) change the code to one compressor per client
and state that results used the shared variant, or re-run (conflicts with the
research freeze).

**Update 2026-12-12 — option (a) applied.** Ordering checked: noise is added
inside every step (`patient_dp.py:400`) and the delta and residual are formed only
afterwards (`hfl_trainer.py:794` then `:837`), so the residual carries only
privatized information. Both manuscripts (`PLDP/sections/method.tex` encoding
paragraph and proof; `paper/sections/method.tex` §encoding, Eq. 11 note and
proof), both limitations sections and the Fig. 1 label now describe the shared
buffer and state that per-client feedback was not evaluated. Status for the
description: VERIFIED consistent with code. Utility effect: still UNVERIFIED.

## Other implementation checks

| # | Item | Evidence | Status | Severity |
|---|---|---|---|---|
| I-2 | Edge/cloud FedAvg weights | `hfl_trainer.py:412-427, 873-881, 969-971` | VERIFIED | — |
| I-3 | τ_e edge rounds, final edge round index | loop `range(1, tau_e+1)`, `hfl_trainer.py:770, 899-904` | VERIFIED | — |
| I-4 | `--n_edges` override actually reassigns devices | `hfl_trainer.py:464-478` | VERIFIED | — |
| I-5 | Frozen encoders send nothing | nnz handling `compression.py:52-63` | VERIFIED | — |
| I-6 | Uplink measured with true payload width | `hfl_trainer.py:853-864` | VERIFIED | — |
| I-7 | Baseline fidelity (HED-FL selection, FL2DP mechanism and shuffler) | `lit_baselines.py`; test R12 | PARTIALLY VERIFIED | major for baseline claims |
| I-8 | ONNX parity with PyTorch | test R3 (max abs 9.5e-7 / 1.4e-6) | VERIFIED | — |
| I-9 | Checkpoint strict loading | test R2 | VERIFIED | — |
| I-10 | Leakage controls in preprocessing (person-level splits, preop-only variables, hour-24 prediction) | preprocessing scripts; manuscript §V | UNVERIFIED in code here | critical for medical claims |
| I-11 | Label definitions (ICU admission; in-unit mortality) | `preprocess_vitaldb.py`, `preprocess_eicu.py`; `partition_meta.json` label field | PARTIALLY VERIFIED (eICU label string read) | major |
| I-12 | Majority-class collapse at threshold 0.5 handled by using AUROC | manuscript §VI-B | VERIFIED (disclosed) | — |
| I-13 | Stale comments (`patient_dp.py:55, 192-194`), legacy shapes (`inference_bench.py:25`) | code | minor documentation | minor |
| I-14 | Uncommitted run state (`git.dirty = True` in headline metadata) | `run_metadata_*.json` | UNRESOLVED | minor–major |

## Medical-AI considerations (C)

- Tasks are clinically meaningful (postoperative ICU admission; ICU mortality)
  but evaluated retrospectively only; no prospective or clinical-utility analysis.
- Calibration of predicted probabilities is not reported (only discrimination and
  a threshold analysis) — UNVERIFIED whether this is needed for the target venue.
- Subgroup/fairness analysis across clients is not reported (future item F10).
- eICU APACHE score in modality B is a clinician-computed summary; disclosed.
