# 02 — System Architecture

> Sources: `PLDP/sections/method.tex` §IV-A/C, `PLDP/figures/fig01_overview_core.pdf`,
> `fig2_backbone.pdf`; code paths below. Status: **extracted** from manuscript
> and **checked against code** where a line reference is given.

## 1. Three tiers

| Tier | Role | Code |
|---|---|---|
| **Client** (hospital, specialty or participant) | Encodes records with frozen encoders; trains the fusion head under patient-level DP; sparsifies and quantizes its update | `SIMULATORS/model/privacy/patient_dp.py:274` (`patient_level_dp_train`); `SIMULATORS/model/utils/compression.py:12` (`GradientCompressor`) |
| **Edge** | Weighted FedAvg over its clients for τ_e = 5 edge rounds per cloud round | `SIMULATORS/model/training/hfl_trainer.py:412` (`edge_fedavg`), loop at `:770` |
| **Cloud** | Weighted FedAvg over edges once per cloud round; broadcast | `hfl_trainer.py:968-992` |

Headline configuration (recorded `argv` of the headline runs, e.g.
`SIMULATORS/results/phase5/o2b_system/eicu_a1/dp_s42/run_metadata_*.json`):
R = 10 cloud rounds, τ_e = 5, two edges (eICU A1 partition and VitalDB),
B = 64 expected patients per step, C = 1.0 (default `hfl_trainer.py:1302`),
top-20 % sparsification, 8-bit quantization (`hfl_trainer.py:1392-1393`),
`--sigma_mode per_client --accountant prv --epsilon 0.9 --epsilon_conf 0.1`,
δ = 1e-5, `--freeze_encoders` with pretrained encoders.

Aggregation weights are **static declared client sizes** (`n_train`), not the
count of records drawn in a round: `hfl_trainer.py:873-881` (edge, via `edge_client_sizes`) and
`:969-971` (cloud). This matches the manuscript's requirement that weights be
public (`method.tex:192-195`).

## 2. Model (`SIMULATORS/model/architecture/hfl_mm_model.py`)

```
modality A (time series, e.g. 18×T)  ─► FeatureEncoder φ_A (multi-scale conv k=3,7,15 → strided conv
                                          → conv+GN+maxpool → 2-layer BiGRU → attention pool) ─► 256-d ┐
modality B (tabular, e.g. 34-d)      ─► FeatureEncoder φ_B (linear 1024, GN, GELU → linear 576) ─► 576-d ┤
                                                                                                        ▼
                                                     concat 832-d ─► LateFusionHead ─► logits
```

- `FeatureEncoder` `:76`, `LateFusionHead` `:109`, `HFLMMHC` `:135`,
  `freeze_encoders` `:217`, `load_pretrained_encoders` `:241`.
- All normalization is GroupNorm/LayerNorm, never BatchNorm (`:10`, `:42`):
  required by assumption A3 (a record's forward pass depends on that record only).
- Under DP only the head is trained: 559,874 of 1,864,227 parameters (30.0 %)
  on VitalDB (figure `fig2_backbone`, generated from the model).

## 3. Encoder configurations (scope matters)

| Corpus | Encoders | Consequence |
|---|---|---|
| eICU | Pretrained on a patient-disjoint public pool (20 % of cases, `SIMULATORS/data/processed/partitions/eicu_a1/public_split_meta.json`); pool-fitted standardization in the end-to-end arm | Guarantee holds **end to end** (A2 satisfied) |
| VitalDB | Oracle encoders (pretrained on the training cohort); disjoint encoders in arm F2 | A2 violated: results compare the private head |
| WEAR | Oracle encoders; one participant per client | Record-level guarantee only |

## 4. Update encoding

Each client update Δ (head parameters only, frozen encoders give exact zeros
and are skipped, `compression.py:52-63`) is reduced to its top-κd coordinates
(κ = 0.2), the values are uniformly quantized to 8 bits, and the
sparsification residual is fed back into the next update.

**Implementation note (was INCONSISTENT with the manuscript; manuscripts corrected 2026-12-12):** one `GradientCompressor`
instance is created for the whole run (`hfl_trainer.py:498`) and its residual
buffer is keyed by parameter name only (`compression.py:44-48, 69-73`), so the
residual left by one client is added to the **next client's** update within a
cloud round; it is cleared once per cloud round (`hfl_trainer.py:992`). The
manuscript says the residual is accumulated locally per client
(`PLDP/sections/method.tex:204`, `:266`). Privacy impact and options: see
`audits/implementation_audit.md` I-1.

## 5. Deployment path

- ONNX export (FP32): `SIMULATORS/model/deploy/onnx_exporter.py:79`; INT8
  quantization evaluated and rejected (P95 2.30 → 17.34 ms on the CPU provider).
- Latency bench: `SIMULATORS/model/deploy/inference_bench.py:121`, results in
  `SIMULATORS/results/phase5/latency_bench/`.
- Network: ns-3 v3.46.1 packet-level simulation (`SIMULATORS/ns3/`,
  `SIMULATORS/scripts/ns3_phase5_integration.py`).
- Energy: CloudSim Plus 8.5.6 model (`SIMULATORS/cloudsim-plus/hfl-simulation/`).

See also `architecture/architecture_overview.md`, `architecture/data_flow.md`,
`architecture/privacy_flow.md`.
