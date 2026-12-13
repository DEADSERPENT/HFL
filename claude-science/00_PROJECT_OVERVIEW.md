# 00 — Project Overview

> Source: `PLDP/sections/introduction.tex`, `model.tex`, `method.tex`,
> `discussion.tex`, `conclusion.tex`; results from `SIMULATORS/results/RESULTS_FINAL.md`.
> Status: **summarized from the manuscript**; numbers re-checked against result
> files by `PLDP/validate_paper.py` (192/192 checks passed on 2026-12-13).

## 1. Motivation

IoT deployments in medicine (operating room, intensive care, wearables)
produce multimodal streams that cannot be pooled centrally because of consent,
data-protection law and data volume. Federated learning (FL) trains where the
data reside; hierarchical FL adds an edge tier so most aggregation happens
near the data and the wide-area link is used once every several rounds.

Keeping data local does not make it private: membership inference can reveal
whether a record was used. DP-SGD protects whatever unit it clips. In sensing
deployments that unit is a **window** of signal, while every patient
contributes many windows. A record-level guarantee answers "was this window
used?", whereas a clinical deployment must answer "was this **patient** used?".
Converting by group privacy at the group sizes in these data turns ε = 1 into
ε ≈ 8 with δ ≈ 0.09 (manuscript, §I; code docstring
`SIMULATORS/model/privacy/patient_dp.py:22-26`).

## 2. Problem statement

Train a multimodal model across a client–edge–cloud hierarchy so that

1. the participation of any single patient, with **all** of their records, is
   (ε, δ)-differentially private with respect to everything that leaves a
   client (every encoded update, every edge and cloud model);
2. utility stays close to an identical non-private system;
3. the system stays deployable on IoT infrastructure.

Threat model: edge and cloud aggregators are honest-but-curious and part of
the adversary, who may know every record except the target's
(`PLDP/sections/model.tex:85-100`).

## 3. Quantified objectives (pre-specified, `model.tex:106-117`)

| ID | Objective | Target |
|---|---|---|
| O1 | Uplink traffic reduction vs. centralized | ≥ 50 % |
| O1b | Training-round latency reduction | > 0 % |
| O2a | Privacy budget per protected unit | ε ≤ 1 |
| O2b | Utility loss vs. identical non-private system | ≤ 2 points (interval rule) |
| O3a | P95 inference latency | < 100 ms |
| O3b | Update delivery | > 99 % |
| O4 | Energy saving per training round | ≥ 20 % |

## 4. Research gaps (manuscript §I)

1. No patient-level guarantee across a hierarchy.
2. The utility cost of protecting individuals rather than records is unmeasured
   on source-paired multimodal data, and not related to records per individual.
3. Private head-on-frozen-features training is valid end to end only if the
   features were pretrained on a disjoint population; it is unknown whether
   the benefit comes from pretraining or from privatizing fewer parameters.
4. Audits are done per record, which is what a record-level guarantee already protects.

## 5. Research questions

- **RQ1** Can a patient-level guarantee be enforced and accounted across every
  tier, and what utility does it cost?
- **RQ2** How does the cost of protecting patients rather than records scale
  with records per patient?
- **RQ3** Is robustness under a strict budget due to pretrained initialization
  or to privatizing fewer parameters?
- **RQ4** Does the private hierarchy meet the system targets, and how does it
  compare with prior systems and under a patient-level membership-inference audit?

## 6. Claimed contributions (manuscript claims — see `evidence/` for status)

1. Patient-level private training for hierarchical multimodal FL with per-client
   noise calibration, a proof (Theorem 1) and a ledger of every release.
2. A scaling hypothesis: the record-vs-patient utility gap grows as A(1 − 1/k)
   and vanishes at k = 1; motivated by excess-risk bounds (Proposition 1),
   **supported empirically, not proved** (manuscript's own wording).
3. A three-way comparison showing pretrained initialization, not the smaller
   privatized subset, accounts for robustness at small ε.
4. System evaluation on three corpora (up to 187 hospital clients), a
   patient-level LiRA audit with a positive control, and re-implemented
   HED-FL and FL2DP baselines.

The building blocks (user-level DP, DP-SGD, hierarchical FL, LiRA) are not new;
the manuscript states that the contribution is their composition across all
tiers, the proof, and the evaluation.

## 7. Theoretical foundations

- (ε, δ)-DP under the **patient-level neighboring relation** (add/remove all
  records of one patient).
- Poisson-subsampled Gaussian mechanism; adaptive composition over steps;
  **parallel composition** across clients when each patient is at one client (A1).
- Privacy accounting with the PRV numerical accountant (Gopi et al. 2021,
  called the "privacy loss distribution accountant" in the manuscript); Rényi
  DP as a conservative cross-check.
- Excess-risk rates for private ERM (Bassily et al. 2014) motivate the k-law.

Details: `03_PRIVACY_METHODOLOGY.md`.

## 8. Headline results (details and sources: `05_EXPERIMENTAL_RESULTS.md`)

| Result | Value | Verdict |
|---|---|---|
| Uplink reduction | 90.8–96.1 % (three corpora) | O1 met |
| Energy saving per round (modeled) | 72.3–79.6 % | O4 met |
| P95 inference latency (workstation CPU) | ≤ 2.30 ms | O3a met |
| VitalDB (person-level) AUROC cost | −1.18 pts [−1.63, −0.73] (private better) | O2b met |
| eICU AUROC cost, training transcript | 3.10 pts [1.55, 4.65] | O2b **inconclusive** |
| eICU AUROC cost, end to end | 3.88 pts [2.60, 5.17] | O2b **missed** |
| eICU cost with edge-level sampling (transcript / end to end) | 0.21 [0.09, 0.32] / 0.35 [0.08, 0.61] | met, but 2,322× uplink (O1 missed) and secure aggregation assumed |
| WEAR accuracy loss (record-level) | 1.97 pp [1.76, 2.17] | O2b **inconclusive** |
| eICU update delivery at 2 edges | 97.83 % | O3b **fails**; met from 8 edges |
| k-law amplitude, VitalDB | A = 0.1015 | eICU shape transfers, magnitude ≈ 1/9 of forecast |
| Init vs. subset at ε = 0.5 (VitalDB) | +0.199 AUROC from pretrained init; subset ≈ 0 | — |
| LiRA (VitalDB, person-level) | record-level 0.576 vs floor 0.511; patient-level 0.503 vs floor 0.508 | audit consistent with the units |

## 9. Practical healthcare relevance

Protecting the patient matches the question regulators and ethics boards ask:
"was this person's data used?". The study reports what that costs on real
clinical corpora and identifies the drivers: the records per patient and the
client sizes: the cost falls hardest on patients of the smallest hospitals
(10.2 AUROC points on the smallest quarter), even though their noise is a small
share of the global model's. Sampling patients across the hospitals of an edge
removes most of that cost (1.8 points on the smallest quarter, not resolved),
at 2,322 times the uplink.

## 10. Limitations (manuscript §VII-C, abbreviated)

- eICU utility cost inconclusive (transcript) and missed (end to end); WEAR inconclusive.
  Edge-level sampling meets the eICU target only at 2,322× the uplink, with secure aggregation assumed.
- VitalDB and WEAR use oracle encoders (violate A2): their results compare the private head.
- Most VitalDB analyses other than the privacy cost, cost of the unit, baselines and audit are case-level.
- Scaling grids and recipe sweep use three seeds; eICU k-gaps would need ~25 seeds.
- Audit: 16 shadows, VitalDB only; cannot resolve 0.1 % FPR; bounds attacks, does not prove absence of leakage.
- Baselines re-implemented; FL2DP on VitalDB only; round latency simulated; latency timed on a workstation CPU.
- A(1 − 1/k) supported empirically, not proved.

Additional issues found while preparing this workspace: `audits/implementation_audit.md`
and `04_DATASETS_AND_ETHICS.md` §5.
