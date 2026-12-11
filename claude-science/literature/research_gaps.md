# Research Gaps

## As claimed by the manuscript (`PLDP/sections/introduction.tex:41-62`)

| Gap | Claim | How the work addresses it | Remaining weakness |
|---|---|---|---|
| G1 | No patient-level guarantee across a hierarchy | Theorem 1, per-client σ_k, release ledger | Novelty not backed by systematic search (S1); proof text vs shared-residual code (I-1) |
| G2 | Unmeasured cost of the unit vs records per individual | Cost-of-unit experiment; A(1 − 1/k) on VitalDB; external eICU test | Empirical law, 3 seeds; eICU magnitude ≈ 1/9 of forecast; third corpus needed |
| G3 | Implicit disjoint-pretraining condition; init vs subset unknown | Disjoint-pool encoders on eICU; three-way recipe comparison | Oracle encoders on VitalDB/WEAR; 3 seeds |
| G4 | Audits at the wrong unit | Patient-level LiRA with positive control and difficulty floor | VitalDB only; audit budget differs from headline; 16 shadows |

## Gaps that remain after this work (from results and audits)

1. Small-client noise dominates the eICU cost (no mechanism yet to reduce it).
2. Validation-cohort releases are unprotected (checkpoint selection).
3. Private conformal calibration at these cohort sizes fails coverage.
4. No hardware validation of latency/energy; delivery depends on edge count.
5. No calibration/fairness analysis of the private clinical models.

These feed `../10_FUTURE_RESEARCH.md`.
