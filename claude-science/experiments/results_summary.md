# Results Summary (one page)

Full tables and sources: `../05_EXPERIMENTAL_RESULTS.md`.

| RQ | Answer (manuscript) | Strength of evidence |
|---|---|---|
| RQ1 — can a patient-level guarantee be enforced across all tiers, at what cost? | Yes (Theorem 1, per-client σ_k, ledger). Cost: none on VitalDB (−1.18 pts, private better); 3.10 pts on eICU (inconclusive), 3.88 end to end (missed); edge-level sampling: 0.21 / 0.35 (met) at 2,322× uplink, secure aggregation assumed. | Mechanism verified in code; guarantee partially verified; costs verified against result files |
| RQ2 — how does the cost scale with records per patient? | Follows A(1 − 1/k) on VitalDB (A = 0.1015, out-of-sample check passes); eICU reproduces the shape at ≈ 1/9 magnitude; no eICU gap resolved | Empirical, 3 seeds; not proved |
| RQ3 — init or subset? | Pretrained initialization (+0.199 AUROC at ε = 0.5 on VitalDB); subset effect ≈ 0 | 3 seeds, two corpora, consistent across ε |
| RQ4 — system targets, baselines, audit? | O1, O1b, O3a, O4 met on all corpora; O2b met on VitalDB only; O3b fails on eICU at 2 edges (met from 8). 2.2–4.0× less uplink than baselines; HED-FL more accurate on eICU (no guarantee). LiRA: record-level above floor (0.576 vs 0.511), patient-level at floor (0.503 vs 0.508) | Numbers verified; simulation-based for network/energy; audit VitalDB only |
