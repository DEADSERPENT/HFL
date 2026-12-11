# 08 — Literature Review

> Existing literature = the 37 entries in `PLDP/references.bib`, as cited in
> `PLDP/sections/related.tex` and `introduction.tex`. Bibliographic details are
> preserved exactly; verification status is in `literature/verified_references.md`.
> Newly proposed searches are in `literature/search_strategy.md` and are
> clearly separated: **no new paper is cited here**.

## 1. Themes and the works the manuscript uses

| Theme | Cited works (bib key) | Role in this research |
|---|---|---|
| Federated learning | McMahan et al., AISTATS (ref1) | FedAvg baseline algorithm |
| Hierarchical FL | Liu et al., ICC (ref2); De Rango et al. HED-FL 2023 (ref3); Zhang et al. HCEF 2025 (ref4); Mhaisen et al. (ref5) | Communication/energy via an edge tier; no formal privacy |
| Private (hierarchical) FL | Gu et al. FL2DP 2024 (ref9); Zhou et al. RoPPFL 2024 (ref10); Bao et al. 2026 (ref34); Rangwala et al. arXiv:2506.19260 (ref37) | Guarantees, but record-level or without per-tier accounting for grouped individuals |
| Multimodal private clinical FL | Hasan et al. 2026 (ref35); Siva M et al. 2026 (ref36) | Privacy + multimodal clinical data; unit not the individual |
| DP foundations | Dwork & Roth (ref8); Abadi et al. DP-SGD (ref6); Mironov RDP (ref7); Mironov, Talwar, Zhang sampled Gaussian (ref29); Gopi, Lee, Wutschitz PRV (ref33); McSherry & Talwar exp. mechanism (ref30); Smith private quantile (ref24) | Mechanism and accounting |
| User-level DP | McMahan et al., DP recurrent LMs (ref11); Levy et al., user-level privacy (ref32) | Direct precursor: clip at the user, not the example |
| Private fine-tuning | Li et al. (ref12); Yu et al. (ref13) | Head-on-frozen-features training; gap 3 |
| Private ERM theory | Bassily, Smith, Thakurta (ref31) | Rates behind Proposition 1 |
| Membership inference | Shokri et al. (ref14); Yeom et al. (ref15); Watson et al. difficulty calibration (ref16); Carlini et al. LiRA (ref17) | Audit design (positive control, difficulty floor) |
| FL in medicine | Rieke et al. (ref18); Sheller et al. (ref19) | Clinical motivation |
| Datasets | Lee et al. VitalDB (ref20); Bock et al. WEAR 2024 (ref21); Pollard et al. eICU (ref27); Goldberger et al. PhysioNet (ref28) | Corpora |
| Conformal prediction | Vovk et al. (ref22); Angelopoulos & Bates (ref23) | Evaluated (negative) conformal component |
| Edge deployment | Jacob et al. quantization (ref26); Chen & Ran edge review (ref25) | INT8 evaluation, edge context |

## 2. Research gaps claimed (manuscript §I) and their literature support

| Gap | Literature basis in the manuscript | Status |
|---|---|---|
| 1. No patient-level guarantee across a hierarchy | ref3–ref5 (no DP), ref9–ref10 (DP, no edge accounting), ref34/ref37 (hierarchy + privacy), ref35/ref36 (multimodal clinical + privacy) | Claim "to our knowledge, none states its guarantee over an individual whose records are grouped before clipping" — **UNVERIFIED** by a systematic search; user-level DP in FL (ref11, ref32) exists, so novelty rests on the hierarchy + accounting combination |
| 2. Unmeasured cost of the unit vs. records per individual | ref11, ref31, ref32 | UNVERIFIED by systematic search; search strategy S2 |
| 3. Implicit disjoint-pretraining condition | ref12, ref13 | Plausible; UNVERIFIED |
| 4. Audits at the wrong unit | ref14–ref17 | UNVERIFIED by systematic search; user-level MIA literature should be checked (S4) |

## 3. What a reviewer is likely to ask about

- Prior **user-level / group-level DP in federated learning** beyond ref11 and
  ref32 (e.g., client-level DP; user-level DP with heterogeneous contributions).
- **Hierarchical DP accounting** papers beyond ref37.
- **User-level membership inference** / "user inference" attacks.
- **Clinical FL benchmarks on eICU** (e.g., multi-hospital eICU FL studies).

These are search targets only; candidate papers must be verified before use
(`literature/search_strategy.md`).

See `literature/related_work.md`, `literature/research_gaps.md`,
`literature/verified_references.md`.
