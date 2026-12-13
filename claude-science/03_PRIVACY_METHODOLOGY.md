# 03 — Privacy Methodology

> Every statement carries a **source** and a **status**.
> Sources: M = manuscript (`PLDP/sections/…`), C = code (path:line),
> R = result file, D = derivation done for this document.
> Status words are defined in `09_REVIEW_PROTOCOL.md` §2.
> A guarantee is never marked VERIFIED because the manuscript states it.

## 1. Neighboring relation (adjacency)

Two datasets are neighbors if one is obtained from the other by **adding or
removing all records of one patient** (M `model.tex:89-93`). Patients are
identified by a per-window case/person id written by the preprocessor and
grouped by `group_indices_by_patient` (C `SIMULATORS/model/privacy/patient_dp.py:80-93`).

| Corpus | Identity used as "patient" | Status |
|---|---|---|
| VitalDB (headline) | person (`vitaldb_person` partition) | PARTIALLY VERIFIED — partition script `SIMULATORS/scripts/make_person_partitions_vitaldb.py:57`; person mapping not re-audited here |
| VitalDB (most secondary analyses) | case (one surgery); persons with several cases covered only via group privacy | Stated in M `discussion.tex` (Limitations) |
| eICU | `uniquepid` person; A1 partition moves multi-hospital persons to one hospital | PARTIALLY VERIFIED — `SIMULATORS/scripts/make_a1_partition_eicu.py:57`; prior audit 2026-11-02/04 (R `SIMULATORS/results/RESULTS_FINAL.md` §8c) |
| WEAR | one participant = one client; guarantee is **record-level** | Stated in M `setup.tex` |

## 2. Mechanism (one client, one step)

$$q_k=\min\!\left(1,\frac{B}{|\mathcal P_k|}\right),\quad
g_p=\sum_{(x,y)\in W_p}\nabla_{\theta_\text{head}}\ell(f_\theta(x),y),\quad
\bar g_p=g_p\min\!\left(1,\frac{C}{\lVert g_p\rVert_2}\right)$$
$$\tilde g=\frac{1}{q_k|\mathcal P_k|}\Big(\sum_{p\in S}\bar g_p+\mathcal N(0,\sigma_k^2C^2I)\Big)$$

| Element | Manuscript | Code | Status |
|---|---|---|---|
| Poisson sampling of patients at rate q_k | `method.tex:65-71` | `patient_dp.py:329-330, 349-350` | VERIFIED (code inspection) |
| Sum of all of a patient's record gradients (loss × #windows, mean CE) | `method.tex:76-80` | `patient_dp.py:369-374` | VERIFIED for `--class_weight none`, which the headline runs use (default `hfl_trainer.py:1289-1290`). With `balanced`, weighted-mean CE × k is a re-weighted sum, not Σ∇ℓ — sensitivity still bounded by the clip |
| Clip of the **summed** gradient to C | `method.tex:76-82` | `patient_dp.py:383, 389` | VERIFIED |
| At most 64 records per patient enter g_p (fixed public rule) | `method.tex:95-98` | `patient_dp.py:361-362` (first 64 indices) | VERIFIED; truncation shares (4.1 % eICU patients) not re-measured |
| One Gaussian draw N(0, σ²C²I) per step | `method.tex:85-89` | `patient_dp.py:400-401` | VERIFIED |
| Divide by the **expected** batch q_k·n_k, not realized \|S\| | `method.tex:90-94` | `patient_dp.py:333, 402`; regression test R9 | VERIFIED (code + test R9 passed 2026-12-11 on all three datasets) |
| Empty sample still releases noise and is accounted | `method.tex:94` | loop always reaches `:400-409` | VERIFIED |
| Adam on the released gradient (post-processing) | `method.tex:89-90` | `patient_dp.py:325, 404-406` | VERIFIED |
| Steps per call = max(1, ⌊n_k/B⌋) | Eq. (sigma), `method.tex:166-171` | `patient_dp.py:334`; calibration `:146` | VERIFIED (same formula in both places) |
| C = 1.0 | `setup.tex` hyperparameter table | `hfl_trainer.py:1302` default; headline argv does not override | VERIFIED |

## 3. Noise calibration and accounting

$$\sigma_k=\min\{\sigma:\varepsilon_k(\sigma,q_k,T_k)\le\varepsilon\},\qquad T_k=R\,\tau_e\max(1,\lfloor|\mathcal P_k|/B\rfloor)$$

| Element | Source | Status |
|---|---|---|
| Per-client σ_k by bisection on the client's own (q_k, T_k) | C `patient_dp.py:178-209` → `:123-175` | VERIFIED (code) |
| Headline runs use `--sigma_mode per_client --accountant prv` | R `run_metadata_*.json` argv in `SIMULATORS/results/phase5/o2b_system/{vitaldb_person,eicu_a1,eicu_a1_poolnorm}/dp_s42/` | VERIFIED |
| Accountant = Opacus `PRVAccountant` (Gopi, Lee, Wutschitz 2021), called "privacy loss distribution accountant" in M | C `patient_dp.py:212-221`; M `method.tex:172-173` cites ref33 = Gopi et al. | VERIFIED (naming difference only) |
| One accountant per client for the whole run (composition across rounds) | C `PatientPrivacyAccountant` `patient_dp.py:228-253`; instantiated per client `hfl_trainer.py:715-718` | VERIFIED |
| ε_train = 0.9 at δ = 1e-5 achieved | R `privacy_total_*.json` (e.g. `o2b_system/eicu_a1/dp_s42/privacy_total_eicu.json`: ε_train 0.8999995) | VERIFIED (as reported by the accountant) |
| Independent recomputation brackets ε at [0.880, 0.900] (own discretized PLD) and 0.974 (RDP) | R `RESULTS_FINAL.md` §8b, §8c; audit in `pp-hfm-release-review/` (local only, not in the repository) | PARTIALLY VERIFIED — done 2026-11-02/04 by an earlier session; **not re-run** for this package |
| σ_k range on eICU A1: 4.854 / 13.763 / 29.338 (min / median / max) | R `RESULTS_FINAL.md` §8c | PARTIALLY VERIFIED (from summary, not recomputed) |
| Comparisons between configurations use one worst-client σ* with RDP | M `method.tex:178-181` | UNVERIFIED for each comparison arm individually |

δ = 1e-5 is below 1/n for every protected population (eICU ≈ 74k training
persons, VitalDB ≈ 6k): D, NOT a formal requirement but conventional.

## 4. Composition

- **Sequential (adaptive) over steps** within a client: handled by the accountant (§3).
- **Parallel across clients**: valid only if each patient's records sit at one
  client (A1). eICU source partition violates A1 for 2.9 % of training persons;
  their composed bound is ≤ 1.32 / 1.64 / 1.92 for 2 / 3 / 4 hospitals
  (PRV; RDP 1.42 / 1.77 / 2.08) (M `method.tex:411`). Headline eICU privacy-cost
  runs use the A1 partition, where A1 holds. Status: PARTIALLY VERIFIED (from M and R §8c).
- **Conformal release**: ε_conf = 0.1 via the exponential-mechanism quantile
  (Smith 2011) on each client's **validation** split, once per run
  (C `SIMULATORS/model/utils/fedconform_hc.py:96-140`, call `hfl_trainer.py:905-919`,
  total `:1115-1122` with `composition: basic`). See §7 Q-P2 for scope.

## 5. Theorem 1 and its assumptions

> *Under A1–A3 and σ_k from Eq. (sigma), the transcript (every encoded client
> update, every edge and cloud model, the model selected on the validation
> cohort) is (ε, δ)-DP w.r.t. each training patient.* (M `method.tex:241-249`)

| Assumption | Statement (M `method.tex:231-240`) | Holds for | Status |
|---|---|---|---|
| A1 | Each patient's records in the training split of exactly one client; training disjoint from validation | VitalDB person-level, eICU A1 partition; **not** eICU source partition (2.9 %) | PARTIALLY VERIFIED |
| A2 | Architecture, encoders (pretrained on a disjoint pool), hyperparameters, edge map, standardization constants, declared sizes public and fixed | eICU end-to-end arm only | VitalDB/WEAR oracle encoders **violate** A2 (stated in M) |
| A3 | A record's forward pass depends on that record alone | All (GroupNorm/LayerNorm only) | VERIFIED (C `hfl_mm_model.py:10, 42-52`) |

Proof sketch structure (M `method.tex:251-269`): one step = Poisson-subsampled
Gaussian with sensitivity C → adaptive composition over T_k steps → other
clients are post-processing w.r.t. p (A1) → hierarchy (sparsification with a
local residual, quantization, public-weight averaging, broadcast) is
post-processing → selection on a disjoint validation cohort.

Proof review status: **PARTIALLY VERIFIED**. The argument follows the standard
DP-SGD + post-processing template and the code matches the mechanism, with one
exception: the "local residual" step is implemented as a residual **shared
across clients** (§6). That does not break the guarantee (D: the residual is a
deterministic function of client k's privatized output, so adding it to client
k+1's message is post-processing of an already-accounted release), but the
proof text does not describe the code. No formal (machine-checked) proof exists.

## 6. Hierarchy and post-processing

| Step | Data dependence | Status |
|---|---|---|
| Top-κ sparsification + 8-bit quantization | Function of the privatized update | VERIFIED (C `compression.py:24-110`) |
| Error-feedback residual | **Shared buffer across clients** (one compressor, keys = parameter names: `hfl_trainer.py:498`, `compression.py:44-48, 69-73`); reset once per cloud round (`hfl_trainer.py:992`) | Was INCONSISTENT with M; **manuscripts corrected 2026-12-12** to describe the shared buffer. Privacy: post-processing, since noise precedes the residual (`patient_dp.py:400`; `hfl_trainer.py:794` then `:837`). Utility effect of per-client feedback unmeasured |
| Edge weights n_k / N_e | Static declared `n_train` under patient DP (`hfl_trainer.py:873-881`) | VERIFIED |
| Cloud weights N_e / n | Static declared sizes (`hfl_trainer.py:969-971`) | VERIFIED |
| ASWA and edge distillation (data-dependent) | Blocked under patient DP (`hfl_trainer.py:518-522`) | VERIFIED |

## 7. Release ledger (M Table "ledger", `method.tex` ≈ 306-322)

| Release | Population | Protection |
|---|---|---|
| Client updates, edge/cloud models | training | (0.9, 1e-5)-DP per client |
| Selected checkpoint | validation | **none** |
| Conformal threshold (evaluated, not deployed) | validation | ε_conf = 0.1 |
| Standardization constants (headline runs) | training | **none** (measured: removing one person moves any mean ≤ 0.0017 SD) |
| Standardization (eICU end-to-end rerun) | public pool | public |
| Declared sizes, q_k, T_k, σ_k | — | public by design |
| Encoders (disjoint pool) | external | not required |
| Encoders (oracle) | training | violates A2 |

Open points (also in `evidence/unresolved_questions.md`):

- **Q-P1** (CLOSED 2026-12-12: both manuscripts now state per-population budgets.) The headline budget is written "ε ≤ 0.9 (1.0 including the
  conformal release)". The conformal threshold is computed on the
  **validation** cohort, which also selects the checkpoint with no noise. For
  training patients the threshold is post-processing (their ε stays 0.9); for
  validation patients the checkpoint release is unprotected, so ε_conf = 0.1
  is not a complete guarantee for them. Summing 0.9 + 0.1 is conservative for
  training patients but describes no single population. The ledger is
  accurate; the abstract wording could be read as a per-person total.
- **Q-P2** The paper's record-level WEAR budget (0.766, + 0.2 conformal) and
  the LiRA audit budget (ε = 1.0 + 0.5) differ from the headline; any
  comparison across them must state the budget.

## 7b. Variant: edge-level sampling (added 2026-12-13)

`--sampling edge` in `SIMULATORS/model/training/hfl_trainer.py` (commit d969c60). Each edge e
Poisson-samples patients from the union P_e of its clients at q_e = B/|P_e|; clients clip and sum
their sampled patients' gradients; **one** Gaussian draw N(0, σ_e² C²) per edge step; T_e =
R τ_e ⌊|P_e|/B⌋; σ_e by the same PRV bisection. A1 ⇒ each patient at one edge ⇒ parallel
composition across edges (checked at start-up). Manuscript: `method.tex` (calibration subsection,
"Edge-level sampling", and the paragraph after the proof of Theorem 1).

Status: **mechanism VERIFIED in code; deployment assumptions NOT simulated.** The proof additionally
needs secure aggregation (edge sees only the noisy sum; Bonawitz et al. 2017) and distributed,
discretized noise with no colluding client (Kairouz et al. 2021); the guarantee is then
computational. The simulation adds the noise centrally to the edge sum. Uplink is accounted as
clients × steps × head parameters × 4 bytes (dense, per step).

## 8. What is *not* covered

- Validation patients (checkpoint selection without noise) — disclosed.
- Edge-level sampling's secure aggregation and distributed noise — assumed, not simulated.
- Persons at several eICU hospitals in the source partition — bounded, disclosed.
- VitalDB/WEAR end-to-end (oracle encoders, training-fitted constants) — disclosed.
- Side channels (timing, payload size). Payload size per client is
  data-independent in expectation but depends on the number of non-zero
  coordinates after top-k (capped by nnz, `compression.py:52-66`); whether nnz
  can vary with the data under DP noise is **UNVERIFIED** (with Gaussian noise
  all head coordinates are almost surely non-zero, so k is fixed — D, not tested).
- Robustness to malicious aggregators or poisoning — out of scope of the threat model.
