# External First Review — Record and Response (2026-12-12)

**Source:** "PP-HFM First Review Pass: Scientific Assessment of 'Patient-Level
Differential Privacy in Hierarchical Federated Learning for Multimodal Medical
IoT'" (12 pages, generated 2026-12-12). The PDF is kept by the authors outside
git; this file records its points and what was done. The review labels its own
statements as manuscript claim, externally verified, or reasoned inference, and
states that nothing was reproduced. Its privacy points are derivations, not
machine-checked proofs.

**Overall verdict of the review:** the mechanism is sound in substance under its
assumptions. The headline guarantee is not formally clean as worded, the
utility evidence is thin, and the novelty is overclaimed. Best venue: IEEE JBHI,
then IEEE IoT Journal; TII weak; TMI out of scope.

## Points and responses

Status words as in `../09_REVIEW_PROTOCOL.md` §2.

| # | Review point | Checked against code/manuscript | Action | Status |
|---|---|---|---|---|
| 1 | Novelty overclaimed: grouping before clipping is standard user-level DP; the hierarchy is post-processing | Agree | Both papers: "non-exhaustive search", user-level DP cited (ref11, ref32), contribution stated as complete accounting, not a new mechanism | Done in text |
| 2a | "0.9 + 0.1 = 1.0" adds budgets of two populations | Agree (`03_PRIVACY_METHODOLOGY.md` Q-P1) | Both papers: per-population statements; scope tables use "train / conf" | Done in text |
| 2b | Standardization constants fit on training data (VitalDB, WEAR) are not private | Agree; already in the ledger | Abstract and conclusion now say the guarantee is end to end only on eICU | Done in text; re-run with pool constants **not** done (needs training) |
| 2c | Client sizes \|P_k\| determine q_k, T_k, σ_k | Already handled: declared sizes are public (A2; `PLDP/sections/method.tex` "Adjacency and public sizes") | Threat model now states it explicitly | Done in text |
| 3 | Is noise added before the shared error-feedback residual? | **Yes**: noise in every step (`patient_dp.py:400`), delta and residual formed afterwards (`hfl_trainer.py:794` then `:837`) | Both papers describe the shared buffer and the post-processing argument; Fig. 1 relabeled; limitation added | Settled |
| 4 | Weak non-private baseline; AUROCs below published benchmarks; add an APACHE-only baseline | Plausible. Note: admission-only stream (incl. APACHE) scored 0.8221 on eICU, close to the full non-private model | None yet | OPEN — APACHE-only needs no training; tuning baselines needs training | APACHE-only done 2026-12-12 (0.821; non-private model +0.003 unresolved, private −0.028); baseline tuning OPEN (needs training) 
| 5 | Calibration (Brier, slope) missing; majority-class collapse | Agree | None yet; checkpoints (`ckpt.pt` per seed) allow inference-only analysis | OPEN | Done 2026-12-12 (private models underestimate risk; slopes 0.84–1.23; non-private VitalDB slope 0.16) 
| 6 | Seed-only intervals; add patient- and hospital-level bootstrap | Agree | None yet; inference-only | OPEN | Done 2026-12-12 (patient and hospital bootstrap; verdicts unchanged) 
| 7 | k-law: present as sum-then-clip pattern; eICU 1/9 and failed control in main text | Agree; the failed control was already in the main text (`PLDP/sections/results.tex:346`) | Both papers: "pattern of sum-then-clip training", ref38 added, "direct consequence of known rates" | Done in text |
| 8a | Zhang 2025 TMC is the wrong paper | **Disagree**: DOI, title and authors match; the abstract describes several cooperating edge servers (multi-tier) | Description changed to "hierarchical and edge-based" / "edge servers cooperate" | Done in text |
| 8b | Siva M author name | Agree: Crossref given "Adhi Siva", family "M" | Corrected to "A. S. M" in both .bib files | Done |
| 8c | Classic references unchecked | Agree | None | OPEN |
| — | LiRA positive control interval includes its floor | Correct (0.605 [0.528, 0.681] vs floor 0.553) | Interval and floor stated in `PLDP/` results (already disclosed in both) | Done in text |
| — | Fusion: 5/5 positive gives sign-test p = 0.0625 | Correct | Signed-rank p = 0.0625 reported in both papers | Done in text |
| — | Worst-case group size (up to 64 records) for the group-privacy comparison | Correct | Both papers: mean (k = 8) and worst case (64, vacuous) | Done in text |
| — | Ethics/data-use statement; AI-use disclosure; clean-commit reruns | Agree (`../evidence/unresolved_questions.md` Q-E1, Q-A1, Q-R1) | None | OPEN (authors) |

## Verification after the rewrite (2026-12-12)

- `python3 PLDP/validate_paper.py`: 120/120 (build, 11 figures pixel-identical
  including the regenerated Fig. 1, all headline numbers, verdicts).
- `paper/` builds without undefined references (33 pages); `PLDP/` 19 pages.
- Abstracts identical in both papers; abstract length unchanged from the
  previous committed version.
- No results were changed.

## Second pass: methodology critique from the manuscript text (2026-12-12)

The reviewer re-read `method.tex`, `setup.tex` and `discussion.tex` and withdrew
four earlier points as already handled (public client sizes, ledger of
unprotected releases, error-feedback ordering, Proposition 1 labeled a
hypothesis). New points and actions, applied to both papers:

| # | Point | Action | Status |
|---|---|---|---|
| M1 | RQ3 initialization effect measured with oracle encoders (pretrained on the pooled training data) | Qualified in abstract, introduction, results finding, conclusion; limitation added; decomposition not repeated on eICU disjoint encoders | Done in text; experiment OPEN |
| M2 | "Differences unaffected by oracle encoders" asserted | Replaced with "not established" and the unresolved disjoint arm (+0.14 [−0.33, +0.62]) | Done in text |
| M3 | "No cost" / "matches" contradicts the paper's evidence rule | "No resolved difference" / "not worse than" in abstract, results, discussion (HED-FL p = 0.10 stated) | Done in text |
| M4 | Hyperparameter provenance not stated | Stated as not privately selected and outside the guarantee; ledger row added. **Authors should confirm how values were chosen** (git history shows B = 64 set in October 2026 for budget reasons) | Done in text; provenance OPEN |
| M5 | Youden threshold missing from the ledger | Ledger row (PLDP) and scope sentence (paper/) added | Done in text |
| M6 | Failed k = 1 matched-budget control vs Corollary 1 | Discussed where the claim is made (both discussions) | Done in text |
| M7 | Seed-only intervals | Limitation added; bootstrap not computed | Done in text; analysis OPEN |
| M8 | Proposition 1 "tight in the worst case" wording | Replaced by "the standard private-ERM rates" | Done in text |

After this pass: `validate_paper.py` 120/120; `PLDP/` 20 pages (was 19);
`paper/` builds without undefined references; rendered abstract 245 words,
identical in both papers.
