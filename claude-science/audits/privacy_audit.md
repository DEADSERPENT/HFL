# Audit A — Differential Privacy

Date: 2026-12-11. Method: code reading, manuscript reading, regression tests
(17/17 × 3 datasets), result-file inspection. No formal proof checking, no
independent accountant re-run in this session.

| # | What needs verification | Evidence required | Status | Sources | Severity if wrong |
|---|---|---|---|---|---|
| A1 | Neighboring relation is patient-level (all records of one person) | Grouping by person id; partitions person-disjoint | PARTIALLY VERIFIED | `patient_dp.py:80-93`; partition scripts; data not inspected | critical |
| A2 | Per-patient contribution bounded by C regardless of k | Clip after summing | VERIFIED | `patient_dp.py:369-389` | critical |
| A3 | Poisson sampling matches the accountant's assumption | Independent Bernoulli per patient | VERIFIED | `patient_dp.py:349` | critical |
| A4 | Noise N(0, σ_k²C²I) added once per step | Single draw | VERIFIED | `patient_dp.py:400-401` | critical |
| A5 | Divisor is data-independent | Expected batch q_k·n_k | VERIFIED | `patient_dp.py:333, 402`; test R9 | critical |
| A6 | σ_k computed from public quantities only | Inputs: declared sizes, B, steps, ε, δ | VERIFIED | `patient_dp.py:178-209`; `hfl_trainer.py:695-707` | critical |
| A7 | Accounting composes over all steps of all rounds | One accountant per client, step per noise draw | VERIFIED | `patient_dp.py:228-253, 408-409`; `hfl_trainer.py:715-718` | critical |
| A8 | Reported ε_train = 0.9 at δ = 1e-5 for every client | Accountant output; independent recomputation | PARTIALLY VERIFIED | `privacy_total_*.json`; RESULTS_FINAL §8b/§8c (earlier session) | critical |
| A9 | Parallel composition valid (A1) | Each person at one client | PARTIALLY VERIFIED | eICU A1 partition script; VitalDB person partition; not re-audited on data | critical |
| A10 | Multi-hospital eICU persons (source partition) bounded | Composed PRV/RDP bounds | PARTIALLY VERIFIED | `method.tex:411`; RESULTS_FINAL §8c | major |
| A11 | Aggregation weights public | Static declared sizes | VERIFIED | `hfl_trainer.py:873-881, 969-971` | critical |
| A12 | Compression is post-processing | Operates on privatized deltas | VERIFIED (privacy) | `compression.py:24-110` | critical |
| A13 | Residual handling as described ("local") | Per-client buffer | **INCONSISTENT** | VERIFIED 2026-12-12 — manuscripts now describe the shared buffer; noise precedes the residual | major (description); privacy preserved — see implementation audit I-1 |
| A14 | No cross-record operations (A3) | No BatchNorm | VERIFIED | `hfl_mm_model.py:10, 42-52` | critical |
| A15 | End-to-end eICU: encoders and constants from a disjoint pool (A2) | Pool split disjointness; pool-fitted data dir in argv | PARTIALLY VERIFIED | `partitions/eicu_a1/public_split_meta.json` (overlap 0); argv `--data_dir data/processed/eicu_poolnorm` | critical |
| A16 | Validation-cohort releases disclosed | Ledger | VERIFIED (disclosure) | `method.tex` ledger table | major |
| A17 | Conformal release ε_conf = 0.1 correctly composed and scoped | Exponential mechanism + basic composition | PARTIALLY VERIFIED | VERIFIED (wording) 2026-12-12 — budgets now stated per population; mechanism PARTIALLY VERIFIED | minor–major |
| A18 | Theorem 1 proof correct | Line-by-line review | PARTIALLY VERIFIED | PARTIALLY VERIFIED — proof text now matches the implemented error feedback; not formally checked | major |
| A19 | Proposition 1 (k-law motivation) | Rates from private ERM | PARTIALLY VERIFIED | `method.tex:368-379`; relies on ref31; applies to convex case only (stated) | minor (not a privacy claim) |
| A20 | Record-level arms account correctly (Opacus) | Engine reuse per device | VERIFIED (test R6) | `dp_engine.py`; test R6 | major |
| A21 | Data-dependent payload size (side channel) | Constant k after top-k | UNVERIFIED | `compression.py:52-66` (Q-P3) | minor |
| A22 | Group-privacy conversion figure (ε ≈ 8, δ ≈ 0.09 at k = 8) | Formula (kε, k·e^{(k−1)ε}·δ) | VERIFIED — at ε = 1, k = 8, δ = 1e-5: 8 · e⁷ · 1e-5 = 0.0877 | `patient_dp.py:24-26`; `introduction.tex` | minor |

## Summary

The implemented mechanism matches the manuscript's mechanism (A2–A7, A11,
A12, A14 VERIFIED by code). The privacy **guarantee** remains PARTIALLY
VERIFIED: the accountant recomputation and the assumption checks on data were
done by an earlier session and not repeated, and the proof text does not
describe the implemented residual sharing (which, by a post-processing
argument, does not weaken the guarantee).
