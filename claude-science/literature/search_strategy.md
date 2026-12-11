# Literature Search Strategy (proposed — not yet executed)

Nothing in this file is a citation. Every candidate found by these searches
must be verified (title, authors, venue, year, DOI resolved via Crossref or the
publisher) before it enters `verified_references.md` or the manuscript.

## Sources

| Source | Use |
|---|---|
| Semantic Scholar / OpenAlex | Broad ML/DP coverage, citation graphs (forward citations of ref11, ref32, ref37) |
| Crossref | DOI and metadata verification |
| IEEE Xplore | IoT-J, TII, TMC, TNSE, INFOCOM, ICC — hierarchical FL and IoT |
| ACM DL | CCS, IMWUT |
| arXiv (cs.CR, cs.LG, cs.DC) | Recent preprints; check for peer-reviewed versions |
| PubMed | Clinical FL, eICU and VitalDB applications |
| Proceedings of NeurIPS / ICML / ICLR / PETS / IEEE S&P / USENIX Security | DP theory, user-level DP, membership inference |

## Searches

| ID | Purpose (gap) | Query terms (combine with AND/OR) | Inclusion |
|---|---|---|---|
| S1 | Gap 1: patient/user-level DP **in hierarchical** FL | ("user-level" OR "individual-level" OR "patient-level" OR "group-level") AND "differential privacy" AND ("hierarchical federated" OR "client-edge-cloud" OR "edge aggregation") | Formal guarantee stated per individual across ≥ 2 aggregation tiers |
| S2 | Gap 2: cost of user-level vs example-level DP vs contributions per user | "user-level differential privacy" AND ("number of samples per user" OR "contribution bounding" OR "heterogeneous contributions") | Empirical or theoretical utility comparison |
| S3 | Gap 3: private fine-tuning with public pretraining, disjointness | "differentially private fine-tuning" AND ("public pretraining" OR "public data") AND ("distribution shift" OR "overlap" OR "contamination") | Discusses pretraining-data overlap with private data |
| S4 | Gap 4: user-level membership inference / user inference | ("user inference" OR "user-level membership inference" OR "patient-level membership") AND attack | Attack at the individual, not the record |
| S5 | DP FL on eICU / VitalDB / ICU data | ("eICU" OR "VitalDB" OR "intensive care") AND "federated" AND "differential privacy" | Clinical corpora; report ε and unit |
| S6 | Hierarchical DP accounting | "hierarchical" AND "privacy accounting" AND federated | Per-tier accounting |
| S7 | Multimodal clinical FL with privacy | "multimodal" AND "federated" AND ("medical" OR "clinical") AND "differential privacy" | Paired modalities |
| S8 | Compression + DP in FL (error feedback under DP) | "error feedback" AND "differential privacy" AND federated | Relevant to implementation finding I-1 |
| S9 | Clinical ML reproducibility | "reproducibility" AND ("clinical machine learning" OR "medical AI") AND (checklist OR guideline) | Reporting standards (e.g., for TRIPOD-type checklists — verify names) |

## Procedure

1. Run each search; export results with DOIs.
2. Screen titles/abstracts against the inclusion column; record exclusions with reason.
3. Verify metadata of every included paper via Crossref.
4. Record each included paper in `related_work.md` under "Newly identified (verified)",
   with what it implies for the corresponding gap.
5. Re-assess the novelty wording in `PLDP/sections/introduction.tex` (gap 1:
   "to our knowledge, none…") against S1 results.
