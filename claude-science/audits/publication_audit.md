# Audit F/G — Scientific Writing and Publication Readiness

Date: 2026-12-11. Target venues named in the project: IEEE Internet of Things
Journal or IEEE Transactions on Industrial Informatics (venue not yet chosen).

| # | Item | Evidence | Status | Severity |
|---|---|---|---|---|
| P1 | Builds cleanly; references and citations resolve | `validate_paper.py` A | VERIFIED | — |
| P2 | Abstract ≤ 250 words; identical in `PLDP/` and `paper/` | 240 words; check A | VERIFIED | — |
| P3 | Claims scoped to evidence (partition, encoders, unit, budget) | `evidence/claim_to_experiment_matrix.md` | PARTIALLY VERIFIED (headline claims checked) | major |
| P4 | Negative and inconclusive results reported | `05_EXPERIMENTAL_RESULTS.md` §10 vs manuscript | VERIFIED for those listed | — |
| P5 | Algorithm description matches code | residual sharing (I-1) | **INCONSISTENT** | VERIFIED 2026-12-12 (description now matches code) |
| P6 | Budget wording "1.0 including the conformal release" | Q-P1 | PARTIALLY VERIFIED | VERIFIED 2026-12-12 (two-population wording) |
| P7 | Novelty claim supported by a systematic search | Q-L1 | UNVERIFIED | PARTIALLY VERIFIED — wording narrowed 2026-12-12; systematic search open |
| P8 | Length vs venue limits | 19 pages; planned 16; length cut deferred until venue chosen | OPEN | major for submission |
| P9 | Ethics statement (approval/waiver) | not in repository | UNVERIFIED (Q-E1) | minor–major (venue-dependent) |
| P10 | Data availability statement | `backmatter.tex` | VERIFIED (present, licenses stated) | — |
| P11 | Code availability | "released upon publication" | stated | — |
| P12 | AI-assistance disclosure | `PLDP/sections/backmatter.tex:19-21`: the Acknowledgment was removed at the authors' request on 2026-11-04; the source comment notes that IEEE policy asks for an AI-use disclosure (and any funding statement) there | OPEN — authors' decision; the manuscript currently has no AI-use disclosure | major for IEEE submission |
| P13 | Reference metadata correct | `literature/verified_references.md` | PARTIALLY VERIFIED | PARTIALLY VERIFIED — ref36 corrected, ref38 added, ref4 confirmed 2026-12-12; classics unchecked |
| P14 | Figures readable and data-driven | regeneration + visual check; Fig. 9(c) axis fixed | VERIFIED | — |
| P15 | Repository hygiene before public release | eICU A1 partition in git history (Q-D1) | **INCONSISTENT** with policy | PARTLY RESOLVED — untracked 2026-12-12 (`3fd7531`); history still contains it |

## Verdict for submission

Update 2026-12-12: P5, P6 resolved in text; P7, P13, P15 partly resolved.
Not ready to submit without the authors resolving P8 (length for the chosen
venue), the history part of P15 before the repository is made public, and deciding P12 (AI-use disclosure
under IEEE policy). P6, P7, P9 should be addressed to
pre-empt reviewer comments.
