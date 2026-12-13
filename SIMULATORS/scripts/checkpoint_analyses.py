#!/usr/bin/env python3
"""checkpoint_analyses.py — inference-only analyses of the headline runs.

Answers three review requests WITHOUT any training of the private models:

  1. Calibration of the private and non-private models (Brier score,
     calibration intercept and slope, expected calibration error).
  2. Uncertainty that covers test-population sampling, not only seeds: a
     two-level bootstrap that resamples seeds AND test clusters (persons; on
     eICU also hospitals) and recomputes the paired AUROC cost.
  3. Simple reference models: the APACHE score alone (eICU) and a logistic
     regression on the admission/preoperative features (modality B), fitted
     on the pooled training split. These are cheap, non-private, centralized
     references for "does the learned multimodal model add anything".

Nothing is hard-coded: arms, seeds, data and partition directories, model
shape and the APACHE column are read from the checkpoints, the paired
summaries and the dataset registry / preprocessing metadata.

Stage 1 (GPU, ~minutes): re-run each saved checkpoint on its pooled test
split exactly as the trainer did, verify that the AUROC reproduces the
recorded `run_test.json`, and cache per-window predictions. The cache is
derived from restricted data for eICU and lives in a git-ignored folder.

Stage 2 (CPU): all analyses; writes only AGGREGATE results to
`results/phase5/checkpoint_analyses/checkpoint_analyses.json`.

  python scripts/checkpoint_analyses.py            # both stages
  python scripts/checkpoint_analyses.py --stage 2  # reuse the cache
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

SIM = Path(__file__).resolve().parents[1]
for sub in ("training", "architecture", "privacy", "deploy", "utils"):
    sys.path.insert(0, str(SIM / "model" / sub))
sys.path.insert(0, str(SIM / "model"))
sys.path.insert(0, str(SIM / "data" / "loaders"))
sys.path.insert(0, str(SIM))

O2B = SIM / "results" / "phase5" / "o2b_system"
OUT = SIM / "results" / "phase5" / "checkpoint_analyses"
CACHE = SIM / "data" / "processed" / "_pred_cache"     # git-ignored
ARMS = ("vitaldb_person", "eicu_a1", "eicu_a1_poolnorm")


# ── stage 1: predictions ─────────────────────────────────────────────────────
def predict_all(force=False, arms=ARMS):
    import torch
    from torch.utils.data import ConcatDataset, DataLoader, Subset
    from datasets import get_spec
    from hfl_mm_model import build_hfl_mm_hc
    from hfl_trainer import _model_kw
    from sklearn.metrics import roc_auc_score

    CACHE.mkdir(parents=True, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    for arm in arms:
        seeds = json.loads((O2B / arm / "o2b_paired.json").read_text())["seeds"]
        full_cache = {}
        for kind in ("dp", "nodp"):
            for sd in seeds:
                out = CACHE / f"{arm}_{kind}_s{sd}.npz"
                if out.exists() and not force:
                    continue
                run = O2B / arm / f"{kind}_s{sd}"
                ck = torch.load(run / "ckpt.pt", map_location="cpu", weights_only=False)
                a = argparse.Namespace(**ck["args"])
                os.chdir(SIM)              # checkpoint paths are relative to SIMULATORS/
                key = (a.dataset, a.data_dir)
                if key not in full_cache:
                    full_cache[key] = get_spec(a.dataset).build_full(a.data_dir)
                full_ds = full_cache[key]
                meta = json.loads((Path(a.partition_dir) / "partition_meta.json").read_text())
                subsets, order, devs = [], [], []
                for d in range(meta["n_devices"]):
                    idx = np.load(Path(a.partition_dir) / f"device_{d:02d}_test.npy")
                    subsets.append(Subset(full_ds, idx.tolist()))
                    order.append(idx)
                    devs.append(np.full(len(idx), d, dtype=np.int32))
                loader = DataLoader(ConcatDataset(subsets), batch_size=1024,
                                    num_workers=4, pin_memory=True)
                model = build_hfl_mm_hc(n_classes=a.n_classes, **_model_kw(a)).to(dev)
                model.load_state_dict(ck["model_state"])
                model.eval()
                P, Y = [], []
                with torch.no_grad():
                    for xa, xb, _t, y in loader:
                        P.append(torch.softmax(model(xa.to(dev), xb.to(dev)), -1)[:, 1].cpu())
                        Y.append(y)
                p = torch.cat(P).numpy().astype(np.float64)
                y = torch.cat(Y).numpy().astype(np.int8)
                auc = roc_auc_score(y, p)
                rec = json.loads((run / "run_test.json").read_text())["macro_auc"]
                if abs(auc - rec) > 1e-4:
                    raise SystemExit(f"[FATAL] {arm} {kind} s{sd}: AUROC {auc:.6f} "
                                     f"does not reproduce run_test.json {rec:.6f}")
                np.savez_compressed(out, p=p, y=y, order=np.concatenate(order),
                                    dev=np.concatenate(devs),
                                    data_dir=a.data_dir, partition_dir=a.partition_dir,
                                    dataset=a.dataset)
                print(f"[pred] {arm:18s} {kind:4s} s{sd}  AUROC {auc:.4f} (recorded {rec:.4f})")


# ── helpers ──────────────────────────────────────────────────────────────────
def t_ci(x):
    from scipy import stats
    x = np.asarray(x, float)
    m = x.mean()
    if len(x) < 2:
        return m, m, m
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, m - h, m + h


class WeightedAUC:
    """AUROC under integer case weights (bootstrap counts), O(n) per call.

    Scores are sorted once; ties are grouped so the result equals the
    Mann-Whitney AUROC with half credit for ties (identical to sklearn's
    roc_auc_score at unit weights)."""

    def __init__(self, score, y):
        o = np.argsort(score, kind="mergesort")
        s = score[o]
        self.o, self.y = o, y[o].astype(bool)
        self.grp = np.concatenate([[0], np.cumsum(s[1:] != s[:-1])])
        self.ngrp = self.grp[-1] + 1

    def __call__(self, w):
        w = w[self.o]
        wp = np.bincount(self.grp, weights=w * self.y, minlength=self.ngrp)
        wn = np.bincount(self.grp, weights=w * ~self.y, minlength=self.ngrp)
        below = np.cumsum(wn) - wn            # negatives strictly below each group
        num = (wp * (below + 0.5 * wn)).sum()
        den = wp.sum() * wn.sum()
        return num / den if den > 0 else np.nan


def calibration(p, y, bins=10):
    from sklearn.linear_model import LogisticRegression
    p = np.clip(p, 1e-7, 1 - 1e-7)
    lg = np.log(p / (1 - p)).reshape(-1, 1)
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(lg, y)
    edges = np.linspace(0, 1, bins + 1)
    b = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    ece = sum(abs(p[b == i].mean() - y[b == i].mean()) * (b == i).mean()
              for i in range(bins) if (b == i).any())
    return {"brier": float(((p - y) ** 2).mean()),
            "cal_slope": float(lr.coef_[0, 0]),
            "cal_intercept": float(lr.intercept_[0]),
            "ece": float(ece),
            "mean_pred": float(p.mean()), "prevalence": float(y.mean()),
            "frac_pred_positive_at_0.5": float((p >= 0.5).mean())}


def load_pred(arm, kind, sd):
    z = np.load(CACHE / f"{arm}_{kind}_s{sd}.npz")
    return {k: z[k] for k in z.files}


# ── stage 2: analyses ────────────────────────────────────────────────────────
def analyze(n_boot, rng_seed):
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(rng_seed)
    res = {"n_boot": n_boot, "rng_seed": rng_seed, "arms": {}}
    os.chdir(SIM)
    for arm in ARMS:
        seeds = json.loads((O2B / arm / "o2b_paired.json").read_text())["seeds"]
        R = {k: {sd: load_pred(arm, k, sd) for sd in seeds} for k in ("dp", "nodp")}
        base = R["dp"][seeds[0]]
        for k in R:                         # identical test set and order in every run
            for sd in seeds:
                assert np.array_equal(R[k][sd]["order"], base["order"]) and \
                       np.array_equal(R[k][sd]["y"], base["y"])
        y = base["y"].astype(int)
        persons = np.load(Path(str(base["data_dir"])) / "meta" / "case_ids.npy")[base["order"]]
        _, pid = np.unique(persons, return_inverse=True)
        hid = base["dev"]
        A = {}
        # point estimates and calibration
        auc = {k: [roc_auc_score(y, R[k][sd]["p"]) for sd in seeds] for k in R}
        cost = [100 * (n - d) for n, d in zip(auc["nodp"], auc["dp"])]
        A["auroc_private"] = float(np.mean(auc["dp"]))
        A["auroc_nonprivate"] = float(np.mean(auc["nodp"]))
        m, lo, hi = t_ci(cost)
        A["cost_pts_seed_t"] = {"mean": m, "ci": [lo, hi]}
        cal = {k: [calibration(R[k][sd]["p"], y) for sd in seeds] for k in R}
        A["calibration"] = {}
        for k in R:
            A["calibration"][k] = {}
            for met in cal[k][0]:
                m, lo, hi = t_ci([c[met] for c in cal[k]])
                A["calibration"][k][met] = {"mean": m, "ci": [lo, hi]}
        for met in ("brier", "cal_slope", "ece"):
            m, lo, hi = t_ci([cd[met] - cn[met] for cd, cn in zip(cal["dp"], cal["nodp"])])
            A["calibration"][f"private_minus_nonprivate_{met}"] = {"mean": m, "ci": [lo, hi]}
        # two-level bootstrap: seeds and clusters
        W = {k: {sd: WeightedAUC(R[k][sd]["p"], y) for sd in seeds} for k in R}
        clusters = {"person": pid}
        if "eicu" in arm:
            clusters["hospital"] = hid
        A["bootstrap"] = {}
        for cname, cid in clusters.items():
            nc = cid.max() + 1
            draws = []
            for _ in range(n_boot):
                w = np.bincount(rng.integers(0, nc, nc), minlength=nc)[cid].astype(float)
                ss = rng.choice(seeds, len(seeds), replace=True)
                draws.append(np.mean([100 * (W["nodp"][s](w) - W["dp"][s](w)) for s in ss]))
            draws = np.array(draws)
            lo, hi = np.percentile(draws, [2.5, 97.5])
            A["bootstrap"][cname] = {
                "clusters": int(nc), "cost_pts_ci": [float(lo), float(hi)],
                "verdict_vs_2pts": ("PASS" if hi <= 2 else "FAIL" if lo > 2 else "INCONCLUSIVE")}
            print(f"[boot] {arm:18s} {cname:8s} n={nc:6d}  cost {np.mean(cost):+.2f} "
                  f"[{lo:+.2f}, {hi:+.2f}]  seed-t [{A['cost_pts_seed_t']['ci'][0]:+.2f}, "
                  f"{A['cost_pts_seed_t']['ci'][1]:+.2f}]")
        res["arms"][arm] = A
    res["references"] = reference_models(rng)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "checkpoint_analyses.json").write_text(json.dumps(res, indent=2))
    print(f"[out] {OUT / 'checkpoint_analyses.json'}")
    return res


def reference_models(rng, n_boot=1000):
    """Non-private, centralized references on the same pooled test windows."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    out = {}
    for arm in ("vitaldb_person", "eicu_a1"):
        seeds = json.loads((O2B / arm / "o2b_paired.json").read_text())["seeds"]
        base = load_pred(arm, "nodp", seeds[0])
        ddir, pdir = Path(str(base["data_dir"])), Path(str(base["partition_dir"]))
        meta = json.loads((pdir / "partition_meta.json").read_text())
        sub = "tabular" if (ddir / "tabular").exists() else "clinical"
        B = np.load(ddir / sub / "features.npy", mmap_mode="r")
        lab_dir = "vitals" if (ddir / "vitals").exists() else "signals"
        Yall = np.load(ddir / lab_dir / "labels.npy")
        tr = np.concatenate([np.load(pdir / f"device_{d:02d}_train.npy")
                             for d in range(meta["n_devices"])])
        te = base["order"]
        y = Yall[te].astype(int)
        assert np.array_equal(y, base["y"].astype(int))
        # modality B is constant within a stay/case: fit on unique train rows
        Xtr, ytr = np.asarray(B[tr]), Yall[tr]
        Xu, ui = np.unique(np.column_stack([Xtr, ytr]), axis=0, return_index=True)
        lr = LogisticRegression(max_iter=2000).fit(Xtr[ui], ytr[ui])
        p_lr = lr.predict_proba(np.asarray(B[te]))[:, 1]
        persons = np.load(ddir / "meta" / "case_ids.npy")[te]
        _, pid = np.unique(persons, return_inverse=True)
        o = {"n_train_unique_rows": int(len(ui)),
             "modalityB_logreg_auroc": float(roc_auc_score(y, p_lr))}
        scores = {"modalityB_logreg": p_lr}
        names = json.loads((ddir / "meta" / "dataset_meta.json").read_text())
        if "eicu" in arm:
            # APACHE score: last modality-B column (preprocess_eicu.py appends it
            # after SCHEMA["tabular_fields"]); z-scoring keeps its ranking.
            from preprocess_eicu import SCHEMA
            col = len(SCHEMA["tabular_fields"])
            assert np.asarray(B[:1]).shape[1] == col + 1 == names["feat_b_dim"]
            scores["apache_only"] = np.asarray(B[te][:, col], dtype=float)
            o["apache_only_auroc"] = float(roc_auc_score(y, scores["apache_only"]))
        # person-level bootstrap CIs and paired difference to the models
        nodp = [load_pred(arm, "nodp", s)["p"] for s in seeds]
        dp = [load_pred(arm, "dp", s)["p"] for s in seeds]
        Wn = [WeightedAUC(p, y) for p in nodp]
        Wd = [WeightedAUC(p, y) for p in dp]
        Wr = {k: WeightedAUC(v, y) for k, v in scores.items()}
        nc = pid.max() + 1
        draws = {k: [] for k in Wr}
        dd = {f"nonprivate_minus_{k}": [] for k in Wr}
        dd.update({f"private_minus_{k}": [] for k in Wr})
        for _ in range(n_boot):
            w = np.bincount(rng.integers(0, nc, nc), minlength=nc)[pid].astype(float)
            an = np.mean([f(w) for f in Wn]); ad = np.mean([f(w) for f in Wd])
            for k, f in Wr.items():
                r = f(w); draws[k].append(r)
                dd[f"nonprivate_minus_{k}"].append(an - r)
                dd[f"private_minus_{k}"].append(ad - r)
        o["person_bootstrap_ci"] = {k: [float(x) for x in np.percentile(v, [2.5, 97.5])]
                                    for k, v in {**draws, **dd}.items()}
        o["point"] = {"nonprivate_model": float(np.mean([roc_auc_score(y, p) for p in nodp])),
                      "private_model": float(np.mean([roc_auc_score(y, p) for p in dp]))}
        out[arm] = o
        print(f"[ref ] {arm}: {json.dumps({k: round(v, 4) for k, v in o.items() if isinstance(v, float)})}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=int, choices=[1, 2])
    ap.add_argument("--n_boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--arms", nargs="+", default=list(ARMS),
                    help="stage 1 only: arms to predict (e.g. the edge-sampling arms)")
    a = ap.parse_args()
    if a.stage in (None, 1):
        predict_all(a.force, a.arms)
    if a.stage in (None, 2):
        analyze(a.n_boot, a.seed)


if __name__ == "__main__":
    main()
