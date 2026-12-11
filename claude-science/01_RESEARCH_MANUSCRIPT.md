# 01 — Research Manuscript

## 1. Where the manuscript lives

| Version | Path | Role |
|---|---|---|
| Condensed IEEE journal paper (**primary**) | `PLDP/` (`main.tex`, `sections/*.tex`, `references.bib`, `figures/`) | 19 pages, IEEEtran journal; target IEEE IoT Journal / IEEE TII |
| Full-record paper | `paper/` | Longer version; keeps the conformal component and extra analyses; abstract identical to `PLDP/` |
| Study report (thesis-style) | `report/` | Not reviewed for this package |
| Built PDF (local, untracked) | `PLDP/PLDP_build.pdf` | Rebuilt 2026-12-11 |

This workspace does **not** copy the manuscript. Read it from the paths above.

## 2. Structure of `PLDP/`

| File | Section | Main claims it carries |
|---|---|---|
| `sections/abstract.tex` | Abstract | Headline numbers (all checked by `validate_paper.py`) |
| `sections/introduction.tex` | I Introduction | Motivation, four gaps, contributions, RQ1–RQ4 |
| `sections/related.tex` | II Related work | Positioning against hierarchical, private and multimodal FL |
| `sections/model.tex` | III System model | Threat model, patient-level neighboring relation, objectives O1–O4 |
| `sections/method.tex` | IV Method | Eqs. (q), (clip), (noise), (sigma), (agg), (quant); Algorithms 1–2; Theorem 1; Corollary 1; Proposition 1; scope table; LiRA (Eq. phi) |
| `sections/setup.tex` | V Setup | Corpora table, encoders, hyperparameters, baselines, statistics |
| `sections/results.tex` | VI Results | Privacy cost, cost of the unit, k-law, recipe, fusion, ablation, audit, baselines, system objectives |
| `sections/discussion.tex` | VII Discussion | Interpretation, limitations |
| `sections/conclusion.tex` | VIII Conclusion | Answers to RQ1–RQ4 |
| `sections/backmatter.tex` | Data/code availability, acknowledgment | Dataset sources and licenses |

## 3. Key equations (as stated in `sections/method.tex`)

Sampling rate (`method.tex:67-71`):
$$q_k = \min\left(1,\ B/|\mathcal{P}_k|\right)$$

Per-patient summed and clipped gradient (`method.tex:76-80`):
$$g_p = \sum_{(x,y)\in W_p} \nabla_{\theta_{\text{head}}}\,\ell(f_\theta(x),y),\qquad \bar g_p = g_p \min\!\left(1, \frac{C}{\lVert g_p\rVert_2}\right)$$

Noisy step, divided by the **expected** batch size (`method.tex:85-89`):
$$\tilde g = \frac{1}{q_k|\mathcal{P}_k|}\Big(\sum_{p\in S}\bar g_p + \mathcal{N}(0,\sigma_k^2C^2 I)\Big)$$

Per-client calibration (`method.tex:166-171`):
$$\sigma_k = \min\{\sigma : \varepsilon_k(\sigma,q_k,T_k)\le\varepsilon\},\qquad T_k = R\,\tau_e\max\!\left(1,\lfloor|\mathcal{P}_k|/B\rfloor\right)$$

Hierarchical aggregation with public weights (`method.tex:187-191`):
$$\theta_e^{(r,s)} = \sum_{k:e(k)=e}\frac{n_k}{N_e}\theta_k^{(r,s)},\qquad \theta^{(r)} = \sum_{e=1}^{E}\frac{N_e}{n}\theta_e^{(r,\tau_e)}$$

Quantization (`method.tex:199-203`):
$$Q(v) = v_{\min} + \operatorname{round}\!\left(\frac{v-v_{\min}}{s}\right)s,\qquad s = \frac{v_{\max}-v_{\min}}{2^b-1}$$

## 4. Formal statements

- **Theorem 1 (Patient-level guarantee)**, `method.tex:241-249`, proof `:251-269`.
  Under A1–A3, the transcript (every encoded update, every edge and cloud model,
  the selected model) is (ε, δ)-DP per training patient.
- **Corollary 1 (Coincidence of the units)**, `method.tex:352-359`: at one
  record per patient, patient- and record-level mechanisms coincide.
- **Proposition 1 (Cost in records per individual)**, `method.tex:368-379`:
  under convex Lipschitz losses, record-level excess risk ≤ c·Λ/(Pk) and
  patient-level ≤ c·Λ/P; with a common constant the gap is A(1 − 1/k).
  The manuscript states the A(1 − 1/k) form is **supported empirically, not
  proved** for the non-convex model actually trained.

## 5. Manuscript state

- Builds without errors; all references and 37 citations resolve; abstract 240 words.
- `PLDP/validate_paper.py` (added 2026-12-11) checks build, figures and 69
  headline numbers against result files: 120/120 pass.
- Research frozen 2026-11-04; edits since are proofreading only.
- 2026-12-12 rewrite (both papers, after the external first review): novelty
  narrowed (user-level DP cited as standard; "non-exhaustive search"), budgets
  stated per population, error-feedback buffer described as implemented,
  A(1 − 1/k) presented as the pattern of sum-then-clip training, ref36 author
  corrected, ref38 (Ghazi et al.) added. See
  `reports/2026-12-12_external_first_review.md`.
