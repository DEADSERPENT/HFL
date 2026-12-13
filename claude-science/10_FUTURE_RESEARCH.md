# 10 — Future Research

> Proposals only. None of these has been run; the research is frozen as of
> 2026-11-04. Each item is tied to a measured gap in `05_EXPERIMENTAL_RESULTS.md`.
> No new model architecture is proposed as a main contribution.

## Priority 1 — Make the guarantee cheaper where it currently fails

**F1. Make edge-level sampling deployable.** *Done (2026-12-13):* sampling
patients across all clients of an edge brings the eICU cost under two points
at ε = 0.9 (0.21 [0.09, 0.32]; 0.35 [0.08, 0.61] end to end), paired 5-seed
comparison on the A1 partition. *Remaining gap:* it needs secure aggregation
with distributed noise (assumed, not simulated) and 2,322× the uplink of the
per-client system. *Question:* can a communication-efficient protocol
(compressed secure aggregation, fewer, larger edge steps, client subsampling)
keep the utility at deployable traffic? *Evidence needed:* simulated secure
aggregation with a discrete mechanism, uplink measured, same budget.

**F2. Clipping around each individual's mean gradient.** *Gap:* the k-law
cost; count-normalized clipping did not recover it (N2e failed). *Question:*
does clipping the per-patient mean (with sensitivity analysis that accounts
for k) improve rates with k as theory suggests? Requires a new privacy proof
before any experiment.

## Priority 2 — Strengthen the evidence for existing claims

**F3. Third corpus for the k-law.** *Gap:* eICU reproduced the shape at ~1/9
of the forecast magnitude; the cause is unresolved (precision ceiling, client
sizes, features). Register the forecast first, as was done for eICU.

**F4. Power for eICU k-gaps.** ~25 seeds would resolve the eICU gaps
(manuscript estimate). A cheaper alternative: fewer k values, more seeds.

**F5. Audit on eICU and at the headline budget.** *Gap:* LiRA ran on VitalDB
only and at ε = 1.0 + 0.5. Extend to eICU (credentialed environment only) and
to the ε = 0.9 headline models; more shadows to reach lower FPR.

**F6. Independent accounting and proof review.** Re-derive ε for every client
with an independent PLD implementation; formalize the hierarchy/post-processing
argument, including the shared-residual implementation (I-1).

## Priority 3 — Deployment realism

**F7. Physical edge hardware.** Latency was timed on a workstation CPU;
delivery and energy are simulated. Measure on representative edge devices.

**F8. Edge topology for large hospital networks.** Delivery fails at two edges
on eICU and is met from eight; study the privacy-utility effect of more edges
(more aggregation stages, same client mechanism).

## Priority 4 — Robustness and generalization

**F9. Missing modalities.** Real deployments lose streams; measure the private
model's robustness when modality A or B is missing at inference and at training.

**F10. Heterogeneous populations.** VitalDB specialties differ 15× in
prevalence; study per-client fairness of the utility cost (which clients pay most).

**F11. Private hyperparameter and checkpoint selection.** Validation patients
are unprotected (checkpoint selection without noise); evaluate private
selection so the guarantee covers the whole released pipeline.

**F12. Independent reproduction.** A third party re-running Level 2–3 of
`07_REPRODUCIBILITY.md`, ideally on a clean checkout with recorded commits
(the headline runs record a dirty tree).

Template for new proposals: `templates/research_idea_template.md`.
