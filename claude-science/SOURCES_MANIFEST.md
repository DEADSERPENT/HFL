# Sources Manifest

**Repository state used:** `DEADSERPENT/HFL`, HEAD `4ade934` (2026-12-11), plus
these uncommitted changes made earlier the same day at the authors' request
(figure/validation pass, not part of building this workspace):
`PLDP/README.md`, `PLDP/sections/conclusion.tex` (interval 4.7 → 4.6),
`PLDP/figures/fig09_system_cost.pdf`, `PLDP/validate_paper.py` (new),
`paper/sections/{abstract,conclusion}.tex`, `paper/figures/fig09_system_cost.{py,pdf,png}`,
`paper/figures/make_method_figures.py`, `presentation_notes/` figure and slides.

**Building this workspace modified no file outside `claude-science/`.**
No dataset, checkpoint, patient-, stay- or hospital-level file was copied.

Mode: **E** = directly extracted (copied values/wording), **S** = summarized,
**D** = independently derived or checked in this session (code reading,
recomputation, tests). Verification: see each document's own status columns;
the summary below is the weakest status that applies to the document as a whole.

| Document | Main sources | Mode | Overall verification | Missing information |
|---|---|---|---|---|
| `README.md` | this workspace | S | — | — |
| `CLAUDE.md` | user instructions; this workspace | S | — | — |
| `00_PROJECT_OVERVIEW.md` | `PLDP/sections/{introduction,model,method,discussion,conclusion}.tex`; `SIMULATORS/results/RESULTS_FINAL.md` | E, S | Headline numbers VERIFIED via `validate_paper.py`; claims as manuscript claims | — |
| `01_RESEARCH_MANUSCRIPT.md` | `PLDP/` source files | E | Equations transcribed from `method.tex` (line refs given) | `report/` not reviewed |
| `02_SYSTEM_ARCHITECTURE.md` | `method.tex`; `hfl_trainer.py`; `compression.py`; `hfl_mm_model.py`; headline `run_metadata_*.json` | E, D | Code references read 2026-12-11 | Deployment hardware specs |
| `03_PRIVACY_METHODOLOGY.md` | `method.tex`, `model.tex`; `patient_dp.py`; `hfl_trainer.py`; `fedconform_hc.py`; `privacy_total_*.json`; `RESULTS_FINAL.md` §8b-c; regression tests | E, D | Mechanism VERIFIED by code; guarantee PARTIALLY VERIFIED | Independent accountant re-run; data-level A1 check |
| `04_DATASETS_AND_ETHICS.md` | `setup.tex`, `backmatter.tex`; `.gitignore`; `git ls-files`; `partitions/eicu_a1/*meta.json` (structure only) | E, D | Corpus stats extracted (not recomputed) | Ethics approval/waiver |
| `05_EXPERIMENTAL_RESULTS.md` | `SIMULATORS/results/**` summary JSONs; `RESULTS_FINAL.md`; `results.tex` | E | Values marked "verified" recomputed by `validate_paper.py`; others copied from `RESULTS_FINAL.md` | Per-seed re-derivation (Level 2) |
| `06_CODEBASE_MAP.md` | source tree (`grep`/read) | D | Line numbers at HEAD 4ade934 | — |
| `07_REPRODUCIBILITY.md` | `RESULTS_FINAL.md` §9; drivers; environment probe | E, D | Levels 1 and tests run; Levels 2–3 not run | Lock file |
| `08_LITERATURE_REVIEW.md` | `references.bib`; `related.tex`; `introduction.tex` | E, S | Positioning = manuscript claims (UNVERIFIED) | Systematic search |
| `09_REVIEW_PROTOCOL.md` | this workspace | S | — | — |
| `10_FUTURE_RESEARCH.md` | results, limitations, audits | S | Proposals only | — |
| `architecture/*` | `02_SYSTEM_ARCHITECTURE.md`, `03_PRIVACY_METHODOLOGY.md`, `06_CODEBASE_MAP.md`; figures fig00/fig01 | S | as sources | — |
| `figures/README.md` | `paper/figures/*.py`; `validate_paper.py` run | D | Regeneration VERIFIED 2026-12-11 | — |
| `evidence/claim_to_code_matrix.md` | manuscript + code | D | per row | CC22 needs data |
| `evidence/claim_to_experiment_matrix.md` | manuscript + result files | D | per row | — |
| `evidence/results_traceability.md` | pipeline + `validate_paper.py` | D | per step | Level 2 not run |
| `evidence/unresolved_questions.md` | all audits | D | open list | — |
| `audits/*.md` | as cited per row | D | per row | as listed |
| `literature/verified_references.md` | `PLDP/references.bib` (generated mechanically); memory note on 2026-10 verification of ref3, ref4, ref9, ref10, ref21 | E | Mostly UNVERIFIED metadata | Crossref checks |
| `literature/{search_strategy,related_work,research_gaps}.md` | manuscript; proposals | S | Searches not executed | — |
| `experiments/*` | `RESULTS_FINAL.md`; scripts folder; result files | E, S | Inventory PARTIALLY VERIFIED | Driver-to-file tracing |
| `templates/*`, `reports/README.md` | — | — | — | — |
| `FINAL_HANDOFF_REPORT.md` | quality-control run on this folder | D | — | — |

## Checks actually performed while building (2026-12-11)

- `python3 PLDP/validate_paper.py` — 120/120 (build, 11 figures pixel-identical, 69 numbers, verdicts).
- `SIMULATORS/tests/test_regression.py` — 17/17 on vitaldb, wear, eicu.
- Code reading of `patient_dp.py` (all), `hfl_trainer.py` (DP setup, round loop, aggregation, conformal, CLI defaults), `compression.py` (compress), `hfl_mm_model.py` (normalization), `fedconform_hc.py` (structure).
- Headline run commands read from `run_metadata_*.json`.
- Group-privacy figure recomputed (8·e⁷·1e-5 = 0.0877).
- `git ls-files` scan for tracked eICU data.

## Not performed

- Independent privacy-accountant recomputation.
- Re-running summary scripts or any training.
- Data-level checks of partitions (requires restricted data).
- Literature searches or Crossref resolution.
