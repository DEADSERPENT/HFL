# Claude Science Research Workspace — PP-HFM

**Research:** *Patient-Level Differential Privacy in Hierarchical Federated
Learning for Multimodal Medical IoT* (system name **PP-HFM**).
**Repository:** `DEADSERPENT/HFL` (private until publication).
**Prepared:** 2026-12-11, from the working tree at commit `4ade934` plus
uncommitted figure/validation fixes of the same day (see `SOURCES_MANIFEST.md`).

This folder is a **documentation and evidence package**. It is not the source
of truth for any result: every number here points back to a file under
`SIMULATORS/results/` or to the manuscript in `PLDP/`. If a number here and a
source file disagree, the source file wins and this folder has a bug.

## What is (and is not) in here

| Included | Not included |
|---|---|
| Plain-language and mathematical descriptions of the method | Any dataset, raw or processed |
| Aggregate results with their source paths | Patient-, stay- or hospital-level records |
| Claim → code and claim → experiment matrices with line numbers | Model checkpoints |
| Audit documents with explicit verification status | Copies of the manuscript source |
| Review and investigation templates | Anything from the eICU-CRD beyond published-style aggregates |

## Reading order

1. `CLAUDE.md` — rules for any AI session using this folder
2. `00_PROJECT_OVERVIEW.md`
3. `03_PRIVACY_METHODOLOGY.md` — before making any privacy statement
4. `05_EXPERIMENTAL_RESULTS.md` — before discussing findings
5. `evidence/` — before asserting that a claim holds
6. `audits/` — current verification status of every area
7. `09_REVIEW_PROTOCOL.md` and `templates/` — for an independent review

## Map

| Path | Content |
|---|---|
| `00_PROJECT_OVERVIEW.md` | Motivation, problem, objectives, RQs, contributions, limitations |
| `01_RESEARCH_MANUSCRIPT.md` | Where the manuscript lives, its structure, claims per section |
| `02_SYSTEM_ARCHITECTURE.md` | Client–edge–cloud system and model |
| `03_PRIVACY_METHODOLOGY.md` | Mechanism, accounting, theorem, assumptions, releases |
| `04_DATASETS_AND_ETHICS.md` | VitalDB, WEAR, eICU-CRD; access terms; data handling |
| `05_EXPERIMENTAL_RESULTS.md` | All headline results, including negative and inconclusive ones |
| `06_CODEBASE_MAP.md` | Navigation guide with file paths and line numbers |
| `07_REPRODUCIBILITY.md` | How to rebuild figures, re-check numbers, re-run experiments |
| `08_LITERATURE_REVIEW.md` | The 37 cited works and the gaps they leave |
| `09_REVIEW_PROTOCOL.md` | How to run an independent scientific review |
| `10_FUTURE_RESEARCH.md` | Follow-up questions grounded in current gaps |
| `architecture/` | Overview, data flow, privacy flow (text diagrams) |
| `figures/README.md` | Paper figures: what each shows, generator, data source |
| `evidence/` | Claim matrices, results traceability, open questions |
| `audits/` | Privacy, implementation, statistical, reproducibility, publication audits |
| `literature/` | Search strategy, related work, gaps, reference status |
| `experiments/` | Inventory, metric definitions, summary, limitations |
| `templates/` | Review and investigation templates |
| `reports/` | Output folder for future reviews (empty) |
| `SOURCES_MANIFEST.md` | Origin and verification status of every document here |
| `FINAL_HANDOFF_REPORT.md` | Quality-control result and READY / NOT READY verdict |

## Findings raised while building this package

Two issues were found that need the authors' decision; they are recorded, not
fixed, because fixing them would change original research files:

1. **Error-feedback residual is shared across clients in the code**, while the
   manuscript said it was "accumulated locally" (`audits/implementation_audit.md`, I-1).
   *2026-12-12: manuscripts corrected to describe the shared buffer.*
2. **The eICU A1 partition folder was tracked in git and pushed**, contrary to
   the project's own data policy (`04_DATASETS_AND_ETHICS.md`, §5).
   *2026-12-12: untracked and ignored; earlier history still contains it.*

An external first review (2026-12-12) and the responses to it are recorded in
`reports/2026-12-12_external_first_review.md`.

## Using it with Claude Science

The intended use is a **clone of the whole HFL repository**, with this folder
inside it. Every path in these documents is relative to the repository root,
so the code, manuscript and result files they cite are available to Claude
Science next to this folder. Point the session at `claude-science/CLAUDE.md` first.

Before cloning, three things must be true (see `FINAL_HANDOFF_REPORT.md`):

1. `claude-science/`, `PLDP/validate_paper.py` and the 2026-12-11 manuscript and
   figure fixes are **committed and pushed**. A clone contains only committed
   files; without this, the folder is absent and the manuscript still shows the
   uncorrected conclusion interval.
2. You have decided about `SIMULATORS/data/processed/partitions/eicu_a1/`
   (per-hospital eICU metadata; `04_DATASETS_AND_ETHICS.md` §5), because a clone
   uploads it to an external service.
3. You accept uploading unpublished research to that service.

### Not in a clone (local machine only)

These are git-ignored. References to them in this folder describe the authors'
machine and cannot be opened in Claude Science:

| Path | Content |
|---|---|
| `SIMULATORS/data/raw/`, `SIMULATORS/data/processed/<dataset>/` | Datasets (restricted or large) |
| `checkpoints/`, `SIMULATORS/checkpoints/` | Model weights |
| `hfl_env/` | Python environment |
| `SIMULATORS/ns3/ns-3-dev/` build | ns-3 build |
| `pp-hfm-release-review/` | 2026-11-02 accounting/release audit (cited as earlier evidence) |
| `PLDP/PLDP_build.pdf` | Built PDF (rebuild with `PLDP/validate_paper.py` or tectonic) |
| `SIMULATORS/results/phase5/.dpfix/`, `.lit/` | Driver completion markers |

Consequence: in Claude Science, Level 1 of `07_REPRODUCIBILITY.md` (number and
figure checks) works if LaTeX and Python are available. The regression tests
and every re-run need the datasets, so they **cannot** run there.
