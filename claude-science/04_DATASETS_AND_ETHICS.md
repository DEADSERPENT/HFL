# 04 — Datasets and Ethics

> Sources: `PLDP/sections/setup.tex` (corpora table), `PLDP/sections/backmatter.tex`
> (data availability), `SIMULATORS/data/loaders/`, `.gitignore`,
> `SIMULATORS/results/RESULTS_FINAL.md` §10. No data is included in this workspace.

## 1. Corpora (manuscript Table "Corpora", `setup.tex`)

| | VitalDB | WEAR | eICU-CRD v2.0 |
|---|---|---|---|
| Domain | Non-cardiac surgery (intraoperative) | Wearable sports activity (not clinical) | Multi-center ICU |
| Clients | 9 surgical specialties | 22 participants | 187 hospitals (of 206; those with < 200 windows or no positive outcome pooled) |
| Individuals | 5,974 (person-level) | 22 | 132,736 |
| Windows train/val/test (k) | 33.5 / 6.8 / 6.9 | 26.4 / 5.4 / 6.0 | 2122 / 564 / 570 |
| Mean records per individual k̄ | 7.9 | ≈ 1,750 | 28.5 |
| Modality A | 10 min of 9 intraoperative trends at 0.5 Hz + 9 missingness indicators (18 ch.) | 12-ch. inertial | First 24 h, 60-min windows, 6 vitals + 6 observation indicators |
| Modality B | 34 preoperative clinical/lab variables | 2048-d I3D video features | Age, sex, admission weight and height, APACHE score |
| Task | Postoperative ICU admission | 18 activities | In-unit mortality (prediction at hour 24; deaths < 24 h excluded) |
| Prevalence | 18.84 % | — | 4.22 % |
| Pairing | Same case | Hardware-synchronized | Same stay (`patientunitstayid`) |
| Privacy unit in results | person (headline); case elsewhere | **record** | person (`uniquepid`) |

Loaders: `SIMULATORS/data/loaders/preprocess_vitaldb.py`, `preprocess_wear.py`,
`preprocess_eicu.py`, `*_dataset.py`; registry `datasets.py:29` (`DatasetSpec`),
`:212` (`get_spec`). Corpus checks: `validate_corpus.py`.

Status: corpus statistics are **extracted from the manuscript**; they were not
recomputed for this package (doing so needs the restricted data).

## 2. Leakage controls (manuscript §V and `04_Questions_and_Answers` Q29)

- Splits by person (or case), never by window.
- Only pre-operative variables in VitalDB modality B; eICU APACHE is computed
  from first-day values and the prediction time is hour 24.
- Explicit missingness indicators.
- Normalization from training data or from a disjoint public pool (eICU end-to-end arm).
- No test individual used to pretrain encoders; the eICU public pool is
  case-disjoint from client train/val/test (`SIMULATORS/data/processed/partitions/eicu_a1/public_split_meta.json`:
  overlap counts 0 at window and case level).
- VitalDB was rebuilt at person level after 55 of 940 test persons were found
  to have a training case in the case-level split.

## 3. Access terms

| Corpus | License / agreement | Redistribution |
|---|---|---|
| VitalDB | CC BY 4.0 (open API) | Allowed with attribution |
| WEAR | CC BY-NC-SA 4.0 | Non-commercial, share-alike |
| eICU-CRD v2.0 (doi:10.13026/C2WM1R) | PhysioNet Credentialed Health Data License 1.5.0 + DUA; credentialing and training required | **No redistribution of records or derived patient-level arrays** |

All corpora are de-identified; the study is secondary analysis with no patient
contact (manuscript Data Availability). Whether institutional ethics review
was obtained or waived is **not documented** in the repository — UNVERIFIED;
the authors should state it in the manuscript if the target journal requires it.

## 4. Rules for anyone using this workspace

1. Do not request, reconstruct or output record-, stay-, patient- or
   hospital-level eICU information, even if a file containing it is reachable.
2. Aggregate metrics (AUROC, ε, counts over the whole cohort) are fine.
3. Small cells: do not report per-hospital outcome counts.
4. When in doubt, treat the data as restricted.

## 5. Data-policy finding (requires the authors' action)

**Status: INCONSISTENT with the project's own data policy.**

The project policy (`.gitignore` lines 131-160; `RESULTS_FINAL.md` §10) says
eICU patient-level arrays and per-hospital counts must never be committed.
However, the folder `SIMULATORS/data/processed/partitions/eicu_a1/` (564 files)
is tracked in git and was pushed to `origin/main` in commit `e81251b`
(2026-11-03, "eicu rerun"):

- `device_NN_{train,val,test}.npy` — integer **window-index** arrays (positions
  into the processed array; no clinical values), one set per hospital;
- `partition_meta.json` — **per-hospital** window counts, patient counts,
  mortality rates and class counts (values deliberately not reproduced here);
- `public_split_meta.json` — aggregate only.

Why it happened: `.gitignore` ignores `SIMULATORS/data/processed/partitions/eicu/`
but not the later `partitions/eicu_a1/` variant.

Risk assessment: the repository is private and the files contain no clinical
values or identifiers, so this is not a public disclosure. It still conflicts
with the stated policy, and the repository's full history would become public
if the repository were made public at publication.

Options for the authors (not executed — each changes the original repository):

1. Add `SIMULATORS/data/processed/partitions/eicu*/` to `.gitignore` and
   `git rm -r --cached` the folder (keeps the files on disk; history still contains them).
2. Before any public release, rewrite history to remove the folder
   (e.g. `git filter-repo`), or publish a fresh repository without history.
3. Check every other `partitions/eicu*` variant with `git check-ignore`.

**Update 2026-12-12:** option 1 done. The folder is untracked
(`git rm -r --cached`; files kept on disk) and `.gitignore` now ignores
`SIMULATORS/data/processed/partitions/eicu*/`. Commits up to and including
`ef4e965` still contain the folder in history, so option 2 remains open before
any public release.

Nothing from this folder was copied into `claude-science/`.
