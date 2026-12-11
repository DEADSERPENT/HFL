# Privacy Flow

Where each population's information goes, and what protects it.
Source: `../03_PRIVACY_METHODOLOGY.md` §7 (manuscript ledger).

```
TRAINING patient p at client k
  records of p ──► Σ grads ──► clip C ──► [Poisson-subsampled Gaussian, σ_k] ──► accountant ε_k ≤ 0.9
                                                │  (everything below is post-processing)
                                                ▼
                       Adam step ─► Δ_k ─► top-k + 8-bit (+ residual*) ─► edge ─► cloud ─► broadcast
  * residual buffer is shared across clients in the code (INCONSISTENT with "local"; still post-processing)

VALIDATION patient v at client k
  records of v ──► checkpoint selection ─────────────────────────────► NO protection (disclosed)
               └─► conformal score ─► exponential-mechanism quantile ─► ε_conf = 0.1

TEST patient t  ──► evaluation only; not part of any released model

PUBLIC pool (eICU) ──► encoder pretraining, standardization constants ─► public (A2 holds)
ORACLE encoders (VitalDB, WEAR) ──► trained on the training cohort ─► A2 violated ─► head-only comparison

PERSON at m > 1 eICU hospitals (source partition only, 2.9 %)
  ──► composes m client mechanisms ─► ε ≤ 1.32 / 1.64 / 1.92 for m = 2 / 3 / 4
```

Public by design: architecture, hyperparameters, edge map, declared sizes
|P_k| and n_k, q_k, T_k, σ_k, aggregation weights.
