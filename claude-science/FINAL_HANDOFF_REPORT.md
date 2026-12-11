# Final Handoff Report

Date: 2026-12-11. Workspace: `claude-science/` in `DEADSERPENT/HFL` (HEAD `4ade934`).

## Verdict

**Workspace: READY**, once the prerequisites for the clone workflow below are
done. Right now a clone would **not** contain this folder, because it is
uncommitted. Before uploading, also read `README.md`, this report and
`04_DATASETS_AND_ETHICS.md` §5.

**Research: NOT READY for journal submission.** This is a separate question
from the workspace. The authors must decide items R1–R4 below first.

## Requirement checklist

| # | Requirement (task brief) | Result |
|---|---|---|
| 1 | Inspect repository, manuscript, code, configs, results, documentation | PASS. Read `PLDP/`, `paper/` (selected), `SIMULATORS/` model, privacy, training, scripts and results, `RESULTS_FINAL.md`, `.gitignore` |
| 2 | Directory structure as specified | PASS. All 42 specified files exist, plus this report |
| 3 | Research overview (motivation, problem, objectives, RQs, contributions, foundations, relevance, limitations) | PASS. `00_PROJECT_OVERVIEW.md` |
| 4 | Privacy methodology with LaTeX, a source for every claim, disagreements flagged | PASS. `03_PRIVACY_METHODOLOGY.md`; one INCONSISTENT item (shared residual) and two wording issues flagged |
| 5 | Results with CIs, seeds, failed and inconclusive results, eICU delivery | PASS. `05_EXPERIMENTAL_RESULTS.md` §1 and §10 |
| 6 | Codebase map with paths and line numbers; claim-to-code matrix | PASS. `06_CODEBASE_MAP.md`; `evidence/claim_to_code_matrix.md` (22 rows) |
| 7 | Audit framework A–G with statuses and severity | PASS. `audits/` (5 files) |
| 8 | Literature workspace, no fabricated references, existing vs proposed separated | PASS. The reference table was generated from `references.bib`; no new citations were added |
| 9 | Future research tied to real gaps; no new-architecture headline | PASS. `10_FUTURE_RESEARCH.md` |
| 10 | CLAUDE.md with the 12 rules | PASS |
| 11 | SOURCES_MANIFEST with origin, mode and verification | PASS |
| 12 | QC: files exist | PASS (42/42) |
| 12 | QC: internal links and paths | PASS. 653 backticked path references resolve. The only non-resolving ones are the repo name and branch name, which are not paths |
| 12 | QC: cited line numbers | PASS. All within file length; 20 key references spot-checked by content |
| 12 | QC: Markdown, equations | PASS. Code fences and display-math delimiters balanced; table column counts consistent |
| 12 | QC: references traceable | PASS. Every key maps to `PLDP/references.bib` |
| 12 | QC: no restricted data copied | PASS. The folder holds only Markdown files and one .gitkeep. One per-hospital example was found in a draft and removed |
| 12 | QC: originals unmodified by this task | PASS. `git status` outside `claude-science/` is identical before and after (checksums match). The earlier, requested figure and validation changes are listed in `SOURCES_MANIFEST.md` |
| 12 | QC: no fabricated results or citations | PASS. Numbers are copied from result files; 69 headline numbers were recomputed by `PLDP/validate_paper.py` (120/120) |
| 12 | QC: consistency across documents | PASS. Key values (3.10, 3.88, 97.83, 0.576, 0.503, 1.97, 0.1015, 0.199, …) and their intervals agree everywhere |
| 13 | Final report | This file |

### Errors in this workspace found and corrected during QC

- I first wrote that the failed matched-budget control (+0.0398) was missing
  from `PLDP/`. It is reported at `PLDP/sections/results.tex:346`. Corrected.
- A wrong Python version (3.10; the actual version is 3.11.18) was corrected.
- Line ranges for cloud aggregation were corrected.
- A per-hospital count from the eICU metadata was removed.
- A reference to a non-existent audits README was fixed.

## Findings that need the authors (none fixed; each changes original files)

| ID | Finding | Severity |
|---|---|---|
| R1 | The code shares one error-feedback residual across clients. The manuscript says it is local per client (`hfl_trainer.py:498`, `compression.py:44-73` vs `method.tex:204, 266`). Privacy holds by post-processing; the description does not match the code | major |
| R2 | `SIMULATORS/data/processed/partitions/eicu_a1/` (564 files, including per-hospital `partition_meta.json`) is tracked and pushed in commit `e81251b`. This is against the project's eICU data policy | major (compliance) |
| R3 | The Acknowledgment was removed, so there is no AI-use disclosure, which IEEE policy expects | major for submission |
| R4 | Length: 19 pages against the planned 16; the venue is not chosen | major for submission |
| R5 | The wording "ε ≤ 0.9 (1.0 including the conformal release)" mixes the training and validation populations | minor–major |
| R6 | The novelty claim for gap 1 is not backed by a systematic search | major for review |
| R7 | Headline runs were made from dirty working trees | minor–major |
| R8 | The ethics approval or waiver statement is not documented | venue-dependent |

## Unverified scientific claims (summary)

- The ε per client was independently recomputed only by an earlier session. Not re-run here.
- Theorem 1's proof was reviewed informally, not formally.
- Assumption A1 (disjointness at the data level) was not checked, because that needs restricted data.
- Summary JSONs were not regenerated from per-seed outputs.
- Baseline fidelity to the HED-FL and FL2DP papers was not re-read.
- The positioning statements about related work, and the novelty claim, are unverified.

## Privacy concerns for manual review

1. R1 (shared residual): confirm the post-processing argument and fix the description or the code.
2. R2 (eICU partition in git): decide whether to untrack it and rewrite history before any public release.
3. Q-P1: state which population each budget protects.
4. Checkpoint selection on the validation cohort is unprotected (disclosed).

## Prerequisites for the clone workflow

You plan to clone the whole repository into Claude Science. A clone holds only
committed files, so before cloning:

- [ ] Commit and push `claude-science/` (currently untracked).
- [ ] Commit and push `PLDP/validate_paper.py` (currently untracked). It is cited throughout this folder.
- [ ] Commit and push the 2026-12-11 fixes. They include the corrected conclusion interval [1.6, 4.6]; without them the clone still shows 4.7, which this folder describes as fixed.
- [ ] Decide R2 first. The clone includes `SIMULATORS/data/processed/partitions/eicu_a1/` (per-hospital eICU metadata) and the full git history.
- [ ] Note that local-only material (datasets, checkpoints, `hfl_env/`, `pp-hfm-release-review/`, built PDF) is not in the clone. The list is in `README.md`.

## Manual tasks before upload

- [ ] Read `README.md`, `CLAUDE.md` and this report.
- [ ] Decide whether unpublished research may be uploaded to an external AI service under your own and your institution's rules. The package holds unpublished results but no restricted data.
- [ ] Do not upload anything from outside `claude-science/`.
- [ ] Do not push `claude-science/` to a public repository. It is untracked; nothing has been committed or pushed.

## How to use it in Claude Science

1. Complete the prerequisites above, then clone the repository into Claude Science.
2. Start each session with: *"Read claude-science/CLAUDE.md and follow it. Begin with claude-science/00_PROJECT_OVERVIEW.md and claude-science/09_REVIEW_PROTOCOL.md."*
3. All paths in the folder are relative to the repository root and resolve in the clone, except the local-only items listed in `README.md`.
4. Ask for outputs in `claude-science/reports/YYYY-MM-DD_<pass>_<topic>.md`. Review them before copying anything back into your own repository.
