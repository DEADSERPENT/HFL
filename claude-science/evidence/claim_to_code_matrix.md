# Claim → Code Matrix

Implementation claims in the manuscript, mapped to code. Read on 2026-12-11.
Status per `../09_REVIEW_PROTOCOL.md` §2.

| # | Manuscript claim (location) | Code (path:line) | Status | Note |
|---|---|---|---|---|
| CC1 | Patients, not records, are Poisson-sampled at q_k = min(1, B/\|P_k\|) (`method.tex:65-71`) | `SIMULATORS/model/privacy/patient_dp.py:329-330, 349-350` | VERIFIED | |
| CC2 | Gradients of all of a patient's records are summed, then clipped to C (`method.tex:76-82`) | `patient_dp.py:369-374, 383, 389` | VERIFIED | Exact for `class_weight=none` (headline runs) |
| CC3 | At most 64 records per patient enter g_p (`method.tex:95-98`) | `patient_dp.py:361-362` | VERIFIED | Truncation statistics not re-measured |
| CC4 | One Gaussian draw N(0, σ²C²I) per step (`method.tex:85-89`) | `patient_dp.py:400-401` | VERIFIED | |
| CC5 | Divide by the expected batch size, not \|S\| (`method.tex:90-94`) | `patient_dp.py:333, 402`; test R9 `SIMULATORS/tests/test_regression.py` | VERIFIED | R9 passed on 3 datasets 2026-12-11 |
| CC6 | Empty steps still release noise (`method.tex:94`) | `patient_dp.py:342-409` (no skip) | VERIFIED | |
| CC7 | Adam on released gradient = post-processing (`method.tex:89-90`) | `patient_dp.py:325, 404-406` | VERIFIED | |
| CC8 | Per-client σ_k, smallest meeting the budget (`method.tex:166-171`) | `patient_dp.py:178-209`, `:123-175`; selected by `--sigma_mode per_client` `hfl_trainer.py:695-707` | VERIFIED | Test R11 passed |
| CC9 | T_k = R τ_e max(1, ⌊\|P_k\|/B⌋) equals steps executed (`method.tex:170-172`) | calibration `patient_dp.py:146`; execution `:334`; n_fl_calls `hfl_trainer.py:608` | VERIFIED | Test R9 checks steps released = accounted |
| CC10 | Accountant: privacy loss distribution (Gopi et al.) (`method.tex:172-173`) | `patient_dp.py:212-221` (Opacus `PRVAccountant`), headline argv `--accountant prv` | VERIFIED | Naming: PRV accountant |
| CC11 | One accountant per client for the run (`method.tex` §IV-C) | `patient_dp.py:228-253`; `hfl_trainer.py:715-718` | VERIFIED | Test R6 (record path) passed |
| CC12 | Aggregation weights are public constants (`method.tex:192-195`) | `hfl_trainer.py:873-881` (edge), `:969-971` (cloud) | VERIFIED | |
| CC13 | Sparsification residual "accumulated locally and added to the next update" (`method.tex:204`, proof `:266`) | `hfl_trainer.py:498` (one compressor), `compression.py:44-48, 69-73` (keyed by parameter name), reset `hfl_trainer.py:992` | VERIFIED (2026-12-12) | Manuscripts updated 2026-12-12 to describe the shared buffer (`method.tex` encoding paragraph and proof in both papers) |
| CC14 | Top-κ sparsification and b-bit uniform quantization (Eq. quant) | `compression.py:24-110` | VERIFIED | κ = 0.2, b = 8 (`hfl_trainer.py:1392-1393`) |
| CC15 | No cross-record operations (A3) | `hfl_mm_model.py:10, 21-52` (GroupNorm/LayerNorm) | VERIFIED | |
| CC16 | Only the head is trained under DP; encoders frozen | `hfl_mm_model.py:217`; `patient_dp.py:320-323` | VERIFIED | |
| CC17 | Data-dependent re-weighting (ASWA, edge distillation) excluded under patient DP | `hfl_trainer.py:518-522` | VERIFIED | Guard raises SystemExit |
| CC18 | Conformal threshold by exponential mechanism, ε_conf = 0.1, once per run (§VI-B, ledger) | `fedconform_hc.py:96-140`; `hfl_trainer.py:905-919, 1115-1122` | VERIFIED (code) | Population = validation split |
| CC19 | Uplink is measured from the deployed encoding | `hfl_trainer.py:852-864`; `SIMULATORS/scripts/measure_uplink.py:82` | VERIFIED (code) | |
| CC20 | Baselines follow their papers (FL2DP exponential-mechanism law, HED-FL group sampling) | `lit_baselines.py:49-186`; test R12 | PARTIALLY VERIFIED | Test passed; fidelity to the original papers not re-read |
| CC21 | LiRA is patient-level with difficulty floor and positive control | `SIMULATORS/scripts/lira_attack.py:183, 219, 444`; `mia_difficulty_floor.py` | PARTIALLY VERIFIED | Structure read; statistics not re-derived |
| CC22 | Validation cohort disjoint from training patients (A1) | partition scripts (`make_person_partitions_vitaldb.py`, `make_a1_partition_eicu.py`) | UNVERIFIED here | Needs data; earlier audits reported it holds |
