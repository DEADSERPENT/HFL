#!/usr/bin/env python3
"""eicu_hospital_analysis.py — why does patient-level privacy cost more on eICU?

Inference-only. Tests the manuscript's explanation that "the cost is set by
the smallest hospitals" with two kinds of evidence, both reproducible without
training:

  A. Mechanism (public quantities only). From the declared client sizes of
     the eICU A1 partition, recompute each hospital's sampling rate q_k, step
     count T_k and noise multiplier sigma_k exactly as the trainer does
     (patient_dp.patient_level_noise_multipliers_per_client, PRV accountant;
     verified against the logged min / median / max), then each hospital's
     share of the Gaussian noise that enters the global model, compared with
     its share of the aggregation weight.

     First-order proxy (SGD view; the trainer uses Adam, which rescales
     steps): one local pass adds noise of per-coordinate std
     sigma_k C / (q_k |P_k|) at each of S_k = max(1, floor(|P_k| / B)) steps,
     so the model change carries variance ~ S_k (sigma_k C / (q_k |P_k|))^2;
     the global model weights client k by w_k = n_k / n. Share_k is
     w_k^2 S_k (sigma_k / (q_k |P_k|))^2 normalized over clients.

  B. Outcome (cached test predictions, git-ignored). Group the TEST windows by
     the size of their hospital (quartiles of |P_k|) and compute the paired
     AUROC cost (non-private minus private, mean over seeds) per group, with a
     hospital-level bootstrap. A model degraded uniformly by global noise
     shows a similar cost in every group.

Causality is not claimed: showing that the smallest hospitals CAUSE the cost
needs retraining without them. Output (aggregate only):
results/phase5/checkpoint_analyses/eicu_hospital_analysis.json
"""
import json
import sys
from pathlib import Path

import numpy as np

SIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIM / "model" / "privacy"))
sys.path.insert(0, str(SIM / "scripts"))
from checkpoint_analyses import WeightedAUC, load_pred  # noqa: E402

ROOT = SIM / "results" / "phase5" / "o2b_system"
OUTDIR = SIM / "results" / "phase5" / "checkpoint_analyses"


def main(arm="eicu_a1", n_boot=2000, seed=20261212):
    """arm: eicu_a1 (client-level sampling, with the mechanism check) or an
    edge-sampling arm such as eicu_a1_edge (outcome part only: with one noise
    draw per edge there are no per-hospital noise multipliers to compare)."""
    import torch
    ARM, O2B = arm, ROOT / arm
    edge = arm.endswith("_edge")
    OUT = OUTDIR / ("eicu_hospital_analysis.json" if arm == "eicu_a1"
                    else f"eicu_hospital_analysis_{arm}.json")
    from patient_dp import patient_level_noise_multipliers_per_client
    rng = np.random.default_rng(seed)
    seeds = json.loads((O2B / "o2b_paired.json").read_text())["seeds"]
    ck = torch.load(O2B / f"dp_s{seeds[0]}" / "ckpt.pt", map_location="cpu", weights_only=False)["args"]
    B, eps, delta = ck["patients_per_batch"], ck["epsilon"], ck["delta"]
    calls = ck["rounds"] * ck["tau_e"]
    pdir = SIM / ck["partition_dir"]
    persons = np.load(SIM / ck["data_dir"] / "meta" / "case_ids.npy")
    meta = json.loads((pdir / "partition_meta.json").read_text())
    K = meta["n_devices"]
    tr = [np.load(pdir / f"device_{d:02d}_train.npy") for d in range(K)]
    P = np.array([len(np.unique(persons[t])) for t in tr])        # |P_k|
    n = np.array([len(t) for t in tr], dtype=float)                 # n_k (public weight)

    # ── A. mechanism ────────────────────────────────────────────────────────
    sig = np.array(patient_level_noise_multipliers_per_client(
        eps, delta, P.tolist(), B, calls, 1, accountant=ck["accountant"]))
    logged = (4.8540, 13.7634, 29.3377)          # from train.log of the client-level arm
    got = (sig.min(), float(np.median(sig)), sig.max())
    if not edge and not np.allclose(got, logged, atol=2e-3):
        raise SystemExit(f"[FATAL] sigma_k does not reproduce the log: {got} vs {logged}")
    q = np.minimum(1.0, B / P)
    S = np.maximum(1, P // B)
    w = n / n.sum()
    noise_std = sig / (q * P)                     # per-step std of the averaged gradient (C = 1)
    share = w ** 2 * S * noise_std ** 2
    share = share / share.sum()
    qrt = np.quantile(P, [0.25, 0.5, 0.75])
    grp = np.digitize(P, qrt)                     # 0..3 = smallest..largest quartile
    full = q >= 1.0
    mech = {"n_clients": int(K), "B": int(B), "sigma_reproduced": [float(x) for x in got],
            "size_quartile_edges_persons": [float(x) for x in qrt],
            "clients_sampling_all_patients_q1": int(full.sum()),
            "by_quartile": []}
    for g in range(4):
        m = grp == g
        mech["by_quartile"].append({
            "quartile": g + 1, "clients": int(m.sum()),
            "persons_range": [int(P[m].min()), int(P[m].max())],
            "median_sigma": float(np.median(sig[m])),
            "median_noise_std_per_step": float(np.median(noise_std[m])),
            "weight_share": float(w[m].sum()), "noise_share": float(share[m].sum())})
    mech["q1_clients"] = {"weight_share": float(w[full].sum()), "noise_share": float(share[full].sum())}
    top = np.argsort(share)[::-1][:10]
    mech["top10_noise_clients"] = {"weight_share": float(w[top].sum()),
                                   "noise_share": float(share[top].sum()),
                                   "median_persons": float(np.median(P[top]))}

    # ── B. outcome by hospital-size group ───────────────────────────────────
    base = load_pred(ARM, "dp", seeds[0])
    y = base["y"].astype(int)
    hosp = base["dev"]
    tg = grp[hosp]                                 # size quartile of each test window's hospital
    R = {k: [load_pred(ARM, k, s)["p"] for s in seeds] for k in ("dp", "nodp")}
    out_g = []
    for g in range(4):
        m = tg == g
        hs = np.unique(hosp[m])
        yy = y[m]
        Wd = [WeightedAUC(p[m], yy) for p in R["dp"]]
        Wn = [WeightedAUC(p[m], yy) for p in R["nodp"]]
        one = np.ones(m.sum())
        cost = np.mean([100 * (fn(one) - fd(one)) for fn, fd in zip(Wn, Wd)])
        hid = np.searchsorted(hs, hosp[m])
        draws = []
        for _ in range(n_boot):
            wgt = np.bincount(rng.integers(0, len(hs), len(hs)), minlength=len(hs))[hid].astype(float)
            ss = rng.choice(len(seeds), len(seeds), replace=True)
            draws.append(np.mean([100 * (Wn[i](wgt) - Wd[i](wgt)) for i in ss]))
        lo, hi = np.percentile(draws, [2.5, 97.5])
        out_g.append({"quartile": g + 1, "test_hospitals": int(len(hs)), "test_windows": int(m.sum()),
                      "test_positives": int(yy.sum()),
                      "auroc_nonprivate": float(np.mean([f(one) for f in Wn])),
                      "auroc_private": float(np.mean([f(one) for f in Wd])),
                      "cost_pts": float(cost), "cost_ci_hospital_bootstrap": [float(lo), float(hi)]})
        print(f"[test] Q{g+1}: {len(hs):3d} hospitals  cost {cost:+.2f} [{lo:+.2f}, {hi:+.2f}]  "
              f"AUROC {out_g[-1]['auroc_nonprivate']:.4f} -> {out_g[-1]['auroc_private']:.4f}")
    if edge:                                       # mechanism describes client-level sampling only
        mech = {"size_quartile_edges_persons": mech["size_quartile_edges_persons"],
                "note": "edge-level sampling: one noise draw per edge step; per-hospital noise not defined"}
    for qd in mech.get("by_quartile", []):
        print(f"[mech] Q{qd['quartile']}: persons {qd['persons_range']}  sigma {qd['median_sigma']:.2f}  "
              f"weight {100*qd['weight_share']:.1f}%  noise {100*qd['noise_share']:.1f}%")
    if not edge: print(f"[mech] q_k = 1 clients: {mech['clients_sampling_all_patients_q1']}  weight "
          f"{100*mech['q1_clients']['weight_share']:.1f}%  noise {100*mech['q1_clients']['noise_share']:.1f}%")
    res = {"arm": ARM, "mechanism": mech, "outcome_by_size_quartile": out_g,
           "proxy_note": "noise share is a first-order SGD proxy; the trainer uses Adam",
           "causality": "not established; requires retraining without the small hospitals"}
    OUT.write_text(json.dumps(res, indent=2))
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main(*(sys.argv[1:2] or ["eicu_a1"]))
