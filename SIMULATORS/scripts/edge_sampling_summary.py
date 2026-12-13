#!/usr/bin/env python3
"""edge_sampling_summary.py — collect the edge-level sampling experiment on eICU.

Reads only results already written by run_edge_sampling_eicu.sh,
checkpoint_analyses.py (--arms ... edge) and eicu_hospital_analysis.py <arm>,
and writes one aggregate file for the manuscript and validate_paper.py:

  results/phase5/o2b_system/edge_sampling_summary.json

For each eICU arm (training transcript, end to end) it reports
  * the cost of privacy under edge sampling (non-private minus private, paired
    by seed, from o2b_paired.json of the *_edge arm);
  * the paired change of the private model, edge minus client sampling;
  * the noise multipliers sigma_e and sampling rates q_e from the run logs;
  * uplink per cloud round under both sampling rules, from run_final.json,
    and against the measured centralized baseline (uplink_measured_eicu.json);
  * the cost by hospital-size quarter (test patients), both sampling rules.
"""
import json
import re
from pathlib import Path

import numpy as np
from scipy import stats

SIM = Path(__file__).resolve().parents[1]
O2B = SIM / "results" / "phase5" / "o2b_system"
CA = SIM / "results" / "phase5" / "checkpoint_analyses"
OUT = O2B / "edge_sampling_summary.json"
METRICS = ("macro_auc", "auprc", "balanced_accuracy_valthr")


def paired(xs):
    x = 100 * np.asarray(xs, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return {"mean": float(x.mean()), "ci": [float(x.mean() - h), float(x.mean() + h)],
            "p": float(stats.ttest_1samp(x, 0).pvalue), "n": int(len(x))}


def main():
    up = json.loads((SIM / "results" / "phase5" / "uplink_measured_eicu.json").read_text())
    central_bytes = up["centralized_mb_per_round"] * 2 ** 20
    res = {"centralized_bytes_per_round": central_bytes, "arms": {}}
    for arm in ("eicu_a1", "eicu_a1_poolnorm"):
        e = O2B / f"{arm}_edge"
        pj = json.loads((e / "o2b_paired.json").read_text())
        seeds = pj["seeds"]
        eps_tr = [json.loads((e / f"dp_s{s}" / "run_final.json").read_text())["epsilon_spent"] for s in seeds]
        eps_cl = [json.loads((O2B / arm / f"dp_s{s}" / "run_final.json").read_text())["epsilon_spent"] for s in seeds]
        o = {"seeds": seeds, "eps_train_max": max(eps_tr), "eps_train_client_arm_max": max(eps_cl),
             "eps_total_reported": pj["eps_spent"], "cost_pts": {}, "edge_minus_client_private_pts": {}}
        for m in METRICS:
            c = pj["metrics"][m]["cost"]
            o["cost_pts"][m] = {"private": pj["metrics"][m]["private"],
                                "reference": pj["metrics"][m]["reference"],
                                "mean": 100 * c["mean"], "ci": [100 * c["ci_low"], 100 * c["ci_high"]],
                                "p": c["p"], "n": c["n"]}
            d = [json.loads((e / f"dp_s{s}" / "run_test.json").read_text())[m]
                 - json.loads((O2B / arm / f"dp_s{s}" / "run_test.json").read_text())[m] for s in seeds]
            o["edge_minus_client_private_pts"][m] = paired(d)
        log = (e / f"dp_s{seeds[0]}" / "train.log").read_text()
        g = re.search(r"EDGE-level sampling: patients per edge \[([\d, ]+)\], q_e \[([\d., ]+)\], "
                      r"sigma_e \[([\d., ]+)\]", log)
        o["patients_per_edge"] = [int(v) for v in g.group(1).split(",")]
        o["q_e"] = [float(v) for v in g.group(2).split(",")]
        o["sigma_e"] = [float(v) for v in g.group(3).split(",")]
        ub_edge = json.loads((e / f"dp_s{seeds[0]}" / "run_final.json").read_text())["uplink_bytes_total"]
        ub_client = json.loads((O2B / arm / f"dp_s{seeds[0]}" / "run_final.json").read_text())["uplink_bytes_total"]
        R = int(re.search(r"--rounds\s+(\d+)", " ".join(json.loads(sorted(
            (e / f"dp_s{seeds[0]}").glob("run_metadata_*.json"))[-1].read_text())["argv"])).group(1))
        o["uplink_bytes_per_round"] = {"edge": ub_edge / R, "client": ub_client / R,
                                       "edge_over_client": ub_edge / ub_client,
                                       "edge_over_centralized": ub_edge / R / central_bytes}
        hq = CA / f"eicu_hospital_analysis_{arm}_edge.json"
        if hq.exists():
            o["cost_by_size_quarter_edge"] = [
                {"quarter": q["quartile"], "cost": q["cost_pts"], "ci": q["cost_ci_hospital_bootstrap"]}
                for q in json.loads(hq.read_text())["outcome_by_size_quartile"]]
        res["arms"][arm] = o
        c = o["cost_pts"]["macro_auc"]
        print(f"{arm:18s} AUROC cost {c['mean']:+.2f} [{c['ci'][0]:+.2f}, {c['ci'][1]:+.2f}]  "
              f"uplink x{o['uplink_bytes_per_round']['edge_over_client']:.0f} vs client, "
              f"x{o['uplink_bytes_per_round']['edge_over_centralized']:.0f} vs centralized")
    base = CA / "eicu_hospital_analysis.json"
    res["cost_by_size_quarter_client_eicu_a1"] = [
        {"quarter": q["quartile"], "cost": q["cost_pts"], "ci": q["cost_ci_hospital_bootstrap"]}
        for q in json.loads(base.read_text())["outcome_by_size_quartile"]]
    OUT.write_text(json.dumps(res, indent=2))
    print(f"[out] {OUT}")


if __name__ == "__main__":
    main()
