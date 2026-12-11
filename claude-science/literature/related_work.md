# Related Work

## A. Existing literature (cited in the manuscript)

Positioning as stated in `PLDP/sections/related.tex` and `introduction.tex`,
summarized. Keys refer to `PLDP/references.bib`; metadata status in
`verified_references.md`.

| Area | Works | How PP-HFM relates (manuscript claim) |
|---|---|---|
| FL and hierarchical FL | ref1, ref2, ref3 (HED-FL), ref4 (HCEF), ref5 | Same client–edge–cloud structure; these provide no formal privacy guarantee. HED-FL re-implemented as a baseline. |
| Private FL in IoT/edge | ref9 (FL2DP), ref10 (RoPPFL) | Provide guarantees but not per-tier accounting for grouped individuals. FL2DP re-implemented; the manuscript argues its candidate set is built from the private value, so it satisfies no finite ε. |
| Hierarchy + privacy (recent) | ref34, ref37 | Join a hierarchy with privacy; per the manuscript, not over individuals whose records are grouped before clipping. |
| Multimodal clinical + privacy (recent) | ref35, ref36 | Privacy with multimodal clinical data; unit not the individual. |
| User-level DP | ref11, ref32 | Direct precursors (clip per user). PP-HFM applies this inside a hierarchy with per-client calibration. |
| Private fine-tuning | ref12, ref13 | Motivation for head-only training; PP-HFM separates initialization from subset effects. |
| DP mechanisms/accounting | ref6, ref7, ref8, ref24, ref29, ref30, ref33 | DP-SGD, RDP, PRV accounting, exponential mechanism and private quantiles. |
| Private ERM theory | ref31 | Rates used in Proposition 1. |
| Membership inference | ref14, ref15, ref16, ref17 | LiRA with difficulty calibration, adapted to the patient unit. |
| FL in medicine | ref18, ref19 | Clinical motivation. |
| Conformal prediction | ref22, ref23 | Evaluated component (negative result). |
| Edge deployment | ref25, ref26 | Edge context; INT8 quantization evaluated and rejected. |
| Datasets | ref20, ref21, ref27, ref28 | Corpora. |

Independent assessment of these positioning claims: **UNVERIFIED**. The
statements above reproduce the manuscript; whether each cited work indeed
lacks the stated property has not been checked against the papers in this package.

## B. Newly identified (verified)

*Empty.* Populate only after running `search_strategy.md` and verifying metadata.
