# Anticipated Questions and Model Answers

Grouped by topic. Answers are short enough to say in 30–60 seconds. Numbers match
`03_Key_Numbers.md`.

---

## A. Concept and Motivation

**Q1. What exactly is new here? User-level DP and hierarchical FL already exist.**
Correct — none of the building blocks is new, and grouping a person's records before clipping is
the standard user-level construction. Because the guarantee is fixed at each client's output, the
edge and cloud tiers are post-processing; we do not claim a new mechanism. The contribution is
(1) instantiating patient-unit DP-SGD inside every client of a client–edge–cloud hierarchy with
complete accounting of every release; (2) per-client noise calibration, valid by parallel
composition; (3) *measuring* the cost of the unit on real clinical data — it follows the A(1 − 1/k)
pattern that standard theory implies for sum-then-clip; (4) separating initialization from the
privatized subset; and (5) a patient-level audit with a positive control. In a non-exhaustive search
we found hierarchical private FL only at client, silo or record granularity.

**Q2. Why not simply use record-level DP and convert with group privacy?**
Because group privacy turns ε = 1 into roughly ε ≈ 8 with δ ≈ 0.09 for an average VitalDB patient
(8 records), and the guarantee must hold for the largest patient: with up to 64 records, ε = 64 and
δ > 1, which is no bound at all. That is not a meaningful clinical guarantee. Fixing the unit at the point of clipping gives ε = 0.9 per patient
directly.

**Q3. Why is the patient the right unit, not the hospital (client-level DP)?**
The legal and ethical question in medicine is about individuals. Client-level DP protects a whole
hospital and needs many hospitals to be affordable; record-level protects too little. The patient is
the unit that matches the question "was this person in the training data?".

**Q4. Why hierarchical FL at all?**
Most aggregation happens near the data, so the wide-area link is used once every several rounds.
That is why uplink falls 90.8–96.1 % and energy 72.3–79.6 %. The ablation shows the hierarchy costs
only about 0.005 AUROC.

---

## B. Mechanism and Proof

**Q5. Explain the mechanism in one sentence.**
At each step each client samples patients, sums all of each sampled patient's gradients, clips the
sum to norm C, adds Gaussian noise once, and divides by the expected batch size.

**Q6. Why divide by the expected batch size and not the actual one?**
The actual number of sampled patients depends on whether a particular patient is present. Dividing by
it would reveal information the accountant does not cover, especially at small hospitals. Dividing by
the public expected size keeps the operation post-processing. We found this issue while writing the
proof and re-ran every patient-level experiment after fixing it.

**Q7. Why different noise per client — doesn't that leak client sizes?**
The multiplier σ_k is computed only from the *declared, public* client size and step count, so it
releases nothing beyond those declared sizes. Validity comes from parallel composition: each patient
is held by one client, so their guarantee is that of their client. Using one worst-case σ would
impose 29.34 on every eICU hospital instead of a median of 13.76.

**Q8. What are the assumptions of the theorem, and do they hold?**
A1: each patient at one client and disjoint from validation. A2: architecture, encoders (pretrained on
a disjoint pool), hyperparameters, edge map, standardization constants and declared sizes are public
and fixed. A3: no cross-record operations such as batch norm. They hold fully for the eICU end-to-end
configuration (disjoint encoders, pool-fitted constants, one hospital per person). For VitalDB and
WEAR the oracle encoders violate A2, so those results are comparisons of the private head, which the
paper states explicitly in a scope table.

**Q9. Is the guarantee end to end?**
Only for the eICU configuration with disjoint encoders and pool-fitted standardization. For the
headline runs it covers the training transcript; standardization constants fitted on training data
are an unprotected release, and we measured its size (removing one person moves any mean by at most
0.0017 SD).

**Q10. How do you know the ε is correct?**
The budget was recomputed independently for every client of every run with the same sampling rates,
step counts, multipliers and δ: the PLD accountant gives [0.880, 0.900] and the looser Rényi
accountant 0.974. Seven of 17 regression checks cover the accounting.

**Q11. What about the 2.9 % of eICU patients at several hospitals?**
For them A1 fails on the source partition, and their per-hospital budgets compose to at most 1.32,
1.64 or 1.92. For the headline privacy-cost runs we built a partition that moves each such person,
with all their records, to their main hospital, so every person has ε = 0.9. The cost of privacy was
unchanged within resolution between the two partitions.

**Q12. Is the validation set protected?**
No. It selects the reported checkpoint without noise, which is conventional in DP-SGD literature. It
is listed in the privacy ledger as unprotected and is disjoint from the training patients.

---

## C. Results

**Q13. Why is the private model better than the non-private one on VitalDB?**
We no longer claim it is. Over seeds the change is −1.18 points (p = 0.002), but when test patients
are resampled too the interval is [−2.95, +0.49], which contains zero. So we say the private head is
*not worse*. The apparent edge is consistent with clipping and noise regularizing a compact head and
with an overconfident non-private reference (calibration slope 0.16); non-private seeds peak in the
first round and then degrade. The experiment does not isolate this, so we say "consistent with".

**Q14. eICU misses the 2-point target. Isn't that a failure?**
It is reported as it is: 3.10 [1.55, 4.65] is inconclusive under the pre-specified interval criterion
and 3.88 end to end is a miss. The cost is uneven: on patients of the smallest quarter of hospitals
it is 10.2 points [4.2, 16.7], against 0.5–3.8 elsewhere. Those hospitals need the most noise, but
with their small weights they add only 0.2 % of the noise in the global model; their own updates are
mostly noise, so the private model learns little specific to their patients. We tested the remedy:
sampling patients across all hospitals of an edge, with everything else unchanged, cuts the cost to
0.21 [0.09, 0.32] (0.35 [0.08, 0.61] end to end), which meets the target, and the smallest quarter's
cost to 1.8 [−0.8, 4.1]. It needs secure aggregation (assumed, not simulated) and 2,322× the uplink,
so the headline system keeps per-client sampling. Non-private HED-FL shows no resolved difference from our
non-private reference, so this gap is the price of the guarantee. The verdicts are unchanged when test
patients and hospitals are resampled (Q31).

**Q15. Explain the k-law in simple terms.**
If each person contributes k records, record-level training "sees" P·k units and patient-level only P.
So the patient-level model cannot exploit additional records per person, while the record-level model
can. The gap therefore grows like A(1 − 1/k): zero at k = 1 and saturating. This follows from
standard private-learning rates for the sum-then-clip estimator, so it is a pattern of this estimator,
not a new law; estimators that clip around each person's mean gradient behave differently. On VitalDB
it fits with one parameter (A = 0.1015) and predicted k = 8 out of sample. One caveat: a matched-budget
grid fails the k = 1 control (+0.040), so part of the gap may come from the implementation.

**Q16. Why did the eICU magnitude not match the forecast?**
The shape and saturation transferred but the magnitude was about one ninth. Plausible reasons are a
lower attainable precision (AUPRC ≈ 0.22 at 4.2 % prevalence versus 0.5) and differences in client
sizes and features. We tested and excluded the budget and the clipping rule. Separating the rest needs
a third corpus. Importantly, the forecast was registered before the corpus was built, so this is an
honest external test.

**Q17. Why AUPRC for the k-law and AUROC elsewhere?**
AUROC is the pre-declared primary measure for the privacy-cost comparisons. For the k-law, AUPRC was
fixed in advance as the primary measure, because the tasks are imbalanced and the registered forecast
was stated in AUPRC; AUROC moves in the same direction (+0.0026 to +0.0159) but is unresolved at
three seeds. Both are reported.

**Q18. Why pretrained initialization rather than head-only training?**
We separated them with three models. Changing only the initialization is worth up to +0.199 AUROC at
ε = 0.5 and grows as the budget tightens; changing only the privatized subset is indistinguishable
from zero. If dimensionality were the reason, the full pretrained model would trail the head-only
model most at small ε — it does not. Head-only training is still used because it reduces communication.
Caveat: this was measured with oracle encoders, pretrained on the training patients themselves, so the
effect includes the value of non-private access to them; we did not repeat it with eICU's disjoint
encoders.

**Q19. Why did fusion not help on eICU?**
The admission stream (0.8221 AUROC) dominates the vital signs (0.7068). In a pre-specified test,
weakening the dominant stream to parity produced a +0.0291 fusion gain on all five seeds (paired
t-test p = 0.019; a signed-rank test gives p = 0.0625, its minimum at five seeds). So balance is
sufficient for a gain; it is not shown to be necessary. Note that the admission stream includes APACHE,
which alone already reaches 0.821 (Q33).

**Q20. Delivery on eICU is 97.83 %. Why?**
187 clients share two edges' wireless medium, causing contention. Centralized training is even worse
(95.11 %). Increasing edges to 8 meets the target in every round; 16 edges give 99.94 %.

---

## D. Audit and Baselines

**Q21. What is LiRA and why use it?**
The likelihood-ratio attack trains shadow models with and without each patient and models the
patient's confidence under both, giving a per-patient calibrated membership score. It is among the
strongest standard membership-inference attacks. We adapted it to the patient unit with 16 shadows.

**Q22. Why a positive control and a difficulty floor?**
A null result is meaningless unless the attack could have detected leakage, so we first show it
detects leakage in a non-private model (0.605 [0.528, 0.681] against a floor of 0.553; the offline
interval touches its floor, while online LiRA, 0.597 [0.586, 0.609], is clearly above it). The difficulty floor removes the effect of members and
non-members simply differing in how hard they are. Patient-level training sits at its floor (0.503 vs
0.508); record-level is above it (0.576 vs 0.511).

**Q23. The predicted attack AUC was 0.7 but you got 0.576. Comment?**
The direction is as predicted and resolved (p < 0.001), but the magnitude is smaller. We report it.
The audit bounds what these attacks achieve; it does not prove absence of leakage, and it cannot
resolve a 0.1 % false-positive rate with 16 shadows.

**Q24. Why is FL2DP leaking more than HED-FL, which has no noise?**
FL2DP builds its candidate set from the private gradient value, so its mechanism satisfies no finite
ε. Adding noise without a valid bound is not a weaker guarantee but no guarantee — and only an audit
reveals it.

**Q25. Are the baselines fair?**
Both were re-implemented from their papers and trained through the same trainer, splits, frozen
encoders, rounds and seeds. FL2DP was run on VitalDB only because its per-coordinate mechanism would
take about two GPU days per seed on eICU. This is listed as a limitation.

---

## E. System and Methodology

**Q26. Are the network and energy results real measurements?**
Uplink payload and inference latency are measured. Delivery and round latency are simulated at packet
level in ns-3 on every round; energy is modeled in CloudSim Plus per tier. Latency was timed on a
workstation CPU, not edge hardware. Confirming on physical hardware is future work.

**Q27. Why not 8-bit quantized inference?**
It was evaluated and rejected: it raised P95 latency from 2.30 ms to 17.34 ms on the CPU provider.

**Q28. Why only 3 or 5 seeds?**
Seed counts were fixed before each comparison and never increased after seeing results, to avoid
optional stopping. Five paired seeds resolve the main effects; three-seed grids estimate trends. We
state that resolving the eICU k-gaps would need about 25 seeds.

**Q29. How did you prevent data leakage?**
Splits by person (or case), never by window; only pre-operative variables in modality B; explicit
missingness indicators; normalization from training data or a disjoint pool; and no test case used
to pretrain encoders. VitalDB was rebuilt at person level after we found 55 of 940 test persons also
had a training case in the case-level split.

**Q30. What would you do next?**
Test a third corpus; make edge-level sampling communication-efficient (it already meets the eICU target,
at 2,322× the uplink) and evaluate its secure aggregation;
clip around each person's mean gradient, which has rates that improve with k; extend the audit to
eICU; and validate on physical edge hardware.

## F. Robustness and the New Analyses

**Q31. Your intervals are over five seeds. Do they cover which patients were in the test set?**
No, so we checked. A two-level bootstrap resampled the seeds together with the test patients, and on
eICU alternatively whole test hospitals, 2,000 times. Every verdict is unchanged: eICU [1.84, 4.29]
inconclusive, end to end [2.63, 5.29] missed. On VitalDB non-inferiority still holds, but the
interval [−2.95, +0.49] now contains zero, so we no longer claim the private model is better.

**Q32. Your private models predict the majority class at 0.5. Are they calibrated?**
No. They rank patients well — calibration slopes 0.84–1.23, so not overconfident — but they
under-predict risk: on VitalDB the mean predicted risk is 0.001 against a true rate of 0.189. The
Brier score is worse by 0.005–0.006. Recalibration would fix the level, but done on the validation
cohort it is another release outside the guarantee unless it is itself private; that is future work.
The non-private VitalDB model is strongly overconfident (slope 0.16), which suggests it overfits.

**Q33. Does your eICU model beat the APACHE score?**
No, and we report it. APACHE alone reaches 0.821 AUROC on the same test data; our non-private model
reaches 0.824 (difference not resolved) and the private model 0.793, about 0.03 below. APACHE is a
published score that needs no training on these patients, so it costs no privacy. On this task private
learning is not worth its cost; we use eICU as a 187-hospital test bed for measuring the price of
patient-level privacy, not as a clinical model. On VitalDB, by contrast, our model clearly beats a
preoperative-only regression (0.832 vs 0.748).

**Q34. Was any model retrained for these analyses?**
No. All 30 saved models were re-run on their test sets; each reproduced its recorded AUROC exactly
before any analysis. The only fitted model is the small preoperative logistic regression reference.

**Q35. Your simulation shares one error-feedback buffer across clients. Does that break privacy?**
No. The residual is formed after the noise has been added, so it is a function of outputs the
accountant already covers — post-processing. A real deployment would keep one buffer per client; the
two may differ in utility, which we state as a limitation.

**Q36. Is ε = 1.0 the total budget, training plus conformal?**
No. The two budgets protect different people. Training patients get ε = 0.9. The conformal threshold
spends ε_conf = 0.1 on validation patients only, who are also used without noise to pick the
checkpoint, so they have no overall guarantee. Budgets of different populations are never added.

---

## G. Quick One-Liners

- **Main result:** patient-level DP across all tiers at ε = 0.9 — not worse on VitalDB, ~3 pts on eICU; verdicts survive test resampling.
- **Main science:** the cost of the unit follows the A(1 − 1/k) pattern of sum-then-clip, measured on real clinical data.
- **Main honesty point:** on eICU the APACHE score alone beats the private model; eICU measures the price, not a clinical benefit.
- **Main practical lesson:** pretrain first; the head-only trick is for bandwidth, not accuracy.
- **Main system result:** 90.8–96.1 % less uplink, 72.3–79.6 % less energy, ≤ 2.3 ms inference.
- **Main audit:** record-level leaks (0.576), patient-level at floor (0.503).
