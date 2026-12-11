# Limitations

## Stated in the manuscript (`PLDP/sections/discussion.tex`, Limitations)

1. **Utility:** eICU cost inconclusive (transcript) and above target end to end; WEAR inconclusive.
2. **Encoders and unit:** VitalDB and WEAR use oracle encoders (upper bounds; disjoint encoders cost 1.57 AUROC points on VitalDB case-level); most VitalDB secondary analyses are case-level; WEAR is record-level; validation cohort selects checkpoints without noise.
3. **Power:** scaling grids and recipe sweep use 3 seeds; ~25 needed to resolve eICU k-gaps.
4. **Audit:** 16 shadows, VitalDB only; cannot resolve 0.1 % FPR; bounds attacks, does not prove absence of leakage.
5. **Baselines and simulation:** re-implemented; FL2DP and baseline audits VitalDB only; round latency compares simulated topologies.
6. **Fusion and theory:** fusion gain shown on VitalDB only (natural setting); A(1 − 1/k) supported empirically, not proved.

## Added by this package (not in the manuscript)

7. Error-feedback residual is shared across clients in the implementation, unlike the description (`../audits/implementation_audit.md` I-1).
8. Headline runs were made from uncommitted working trees (`git.dirty = True`).
9. The audit budget (ε = 1.0 + 0.5) differs from the headline budget (0.9 + 0.1).
10. Latency timed on a workstation CPU; energy modeled; delivery simulated.
11. No calibration, fairness or subgroup analysis.
12. The pre-registration is repository-internal, not on a public registry.
