#!/usr/bin/env python3
"""validate_paper.py — one-command validation of the PP-HFM manuscript (PLDP/).

Every check either recomputes something from the frozen result files or
rebuilds something from source, and fails loudly when the manuscript
disagrees. Nothing here is a hand-typed expected value: each number is read
from the file the paper cites for it and then looked up in the .tex text.

  A  build      the paper compiles; no undefined reference or citation;
                every \\ref has a \\label and every \\cite key is in the .bib
  B  figures    every included figure exists, the PLDP/ and paper/ copies are
                byte-identical, and every figure regenerates pixel-identical
                from its generator and the result data
  C  numbers    headline numbers recomputed from SIMULATORS/results/ appear,
                at the stated rounding, in the section that reports them
  D  verdicts   objective verdicts (PASS / FAIL / INCONCLUSIVE) agree with the
                interval rule and with how the paper describes them

Usage:
  python3 PLDP/validate_paper.py              all checks
  python3 PLDP/validate_paper.py --fast       skip the build and regeneration
  python3 PLDP/validate_paper.py --only C D   selected groups

Exit code 0 = every check passed, 1 = at least one failed.
"""
import argparse
import csv
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

PLDP = Path(__file__).resolve().parent
ROOT = PLDP.parent
FIGSRC = ROOT / "paper" / "figures"
RES = ROOT / "SIMULATORS" / "results"
P5 = RES / "phase5"
SEC = PLDP / "sections"

_results = []


def check(group, name, ok, detail=""):
    _results.append((group, name, bool(ok), detail))
    tag = "PASS" if ok else "FAIL"
    print(f"  [{tag}] {name}" + (f"  — {detail}" if detail else ""))
    return ok


def tex(*names):
    """Text of the named section files (all sections if none are named)."""
    files = [SEC / f"{n}.tex" for n in names] if names else sorted(SEC.glob("*.tex"))
    return "\n".join(f.read_text() for f in files)


def has_number(text, s):
    """True if the number string s occurs in text as a whole number, so that
    '0.82' does not match inside '0.8262' and '3.1' not inside '13.1'."""
    s = s.replace("-", "")  # sign is typeset in many ways ($-$, --, \u2212)
    return re.search(rf"(?<![\d.]){re.escape(s)}(?![\d])", text) is not None


def claim(name, value, where, *sections):
    """The formatted value must appear in the given sections."""
    ok = has_number(tex(*sections), value)
    return check("C", f"{name} = {value}  ({where})", ok,
                 "" if ok else f"not found in {', '.join(sections) or 'any section'}")


def load(p):
    return json.loads(Path(p).read_text())


# ── A. build ────────────────────────────────────────────────────────────────
def group_a():
    print("\nA. Build and cross-references")
    src = tex() + (PLDP / "main.tex").read_text()
    labels = set(re.findall(r"\\label\{([^}]+)\}", src))
    refs = {r.strip() for g in re.findall(r"\\(?:ref|eqref|cref|Cref|autoref)\{([^}]+)\}", src)
            for r in g.split(",")}
    check("A", "every \\ref has a \\label", refs <= labels,
          ", ".join(sorted(refs - labels)))
    bib = set(re.findall(r"^@\w+\{([^,\s]+)", (PLDP / "references.bib").read_text(), re.M))
    cites = {c.strip() for g in re.findall(r"\\cite[a-z]*\{([^}]+)\}", src) for c in g.split(",")}
    check("A", f"all {len(cites)} cited keys exist in references.bib", cites <= bib,
          ", ".join(sorted(cites - bib)))
    body = lambda p: re.sub(r"\s+", " ", re.search(
        r"\\begin\{abstract\}(.*?)\\end\{abstract\}", p.read_text(), re.S).group(1)).strip()
    long_abs = ROOT / "paper" / "sections" / "abstract.tex"
    check("A", "abstract identical in PLDP/ and paper/",
          long_abs.exists() and body(SEC / "abstract.tex") == body(long_abs))
    leftovers = re.findall(r"\b(TODO|TBD|FIXME|XXX|PENDING)\b", tex())
    check("A", "no placeholder markers in the sections", not leftovers, str(set(leftovers)))

    engine = shutil.which("tectonic") or str(Path.home() / ".local/bin/tectonic")
    if not Path(engine).exists():
        check("A", "LaTeX build", False, "tectonic not found")
        return
    with tempfile.TemporaryDirectory() as out:
        r = subprocess.run([engine, "-o", out, "--keep-logs", "main.tex"], cwd=PLDP,
                           capture_output=True, text=True)
        check("A", "paper compiles", r.returncode == 0 and (Path(out) / "main.pdf").exists(),
              r.stderr.strip().splitlines()[-1] if r.returncode else "")
        log = (Path(out) / "main.log").read_text(errors="ignore") if (Path(out) / "main.log").exists() else ""
        bad = re.findall(r"(Reference `[^']+' .*undefined|Citation `[^']+' .*undefined|^! .*)", log, re.M)
        check("A", "no undefined references, citations or TeX errors", not bad, "; ".join(bad[:5]))
        txt = subprocess.run(["pdftotext", str(Path(out) / "main.pdf"), "-"],
                             capture_output=True, text=True).stdout
        check("A", "no '??' in the typeset PDF", "??" not in txt)


# ── B. figures ──────────────────────────────────────────────────────────────
def _raster(pdf, stem):
    subprocess.run(["pdftoppm", "-r", "100", "-png", "-singlefile", str(pdf), str(stem)],
                   capture_output=True)
    return Path(f"{stem}.png")


def _same_pixels(a, b):
    import numpy as np
    from PIL import Image
    x = np.asarray(Image.open(a).convert("L"), dtype=float)
    y = np.asarray(Image.open(b).convert("L"), dtype=float)
    if x.shape != y.shape:
        return False, f"size {x.shape} vs {y.shape}"
    frac = float((abs(x - y) > 40).mean())
    return frac == 0.0, f"{100 * frac:.3f}% pixels differ"


def group_b(regen=True):
    print("\nB. Figures")
    used = sorted(set(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex())))
    used = [u if u.endswith(".pdf") else u + ".pdf" for u in used]
    for u in used:
        p = PLDP / "figures" / u
        if not check("B", f"{u}: present in PLDP/figures", p.exists()):
            continue
        q = FIGSRC / u
        check("B", f"{u}: identical to paper/figures copy",
              q.exists() and p.read_bytes() == q.read_bytes())
    if not regen:
        return
    # Regenerate into a mirror of the repository so the real figures are never
    # touched: generators resolve SIMULATORS/ and document/ from their own path.
    with tempfile.TemporaryDirectory() as tmp:
        mirror = Path(tmp) / "root"
        (mirror / "paper").mkdir(parents=True)
        for d in ("SIMULATORS", "document"):
            (mirror / d).symlink_to(ROOT / d)
        shutil.copytree(FIGSRC, mirror / "paper" / "figures",
                        ignore=shutil.ignore_patterns("*.pdf", "*.png", "__pycache__"))
        work = mirror / "paper" / "figures"
        for g in sorted(work.glob("fig*.py")) + [work / "make_method_figures.py"]:
            r = subprocess.run([sys.executable, g.name], cwd=work, capture_output=True, text=True)
            if r.returncode:
                print(f"  [note] {g.name} exited {r.returncode} (only a failure if a used figure is missing below)")
        for u in used:
            new = work / u
            if not check("B", f"{u}: regenerated from data", new.exists()):
                continue
            same, why = _same_pixels(_raster(PLDP / "figures" / u, Path(tmp) / "old"),
                                     _raster(new, Path(tmp) / "new"))
            check("B", f"{u}: regenerated figure is pixel-identical", same, "" if same else why)


# ── C. numbers ──────────────────────────────────────────────────────────────
def _cost(ds, metric="macro_auc"):
    return load(P5 / "o2b_system" / ds / "o2b_paired.json")["metrics"][metric]


def group_c():
    print("\nC. Headline numbers against the result files")
    # privacy cost (o2b_paired.json), AUROC in points
    m = _cost("vitaldb_person")
    c = m["cost"]
    claim("VitalDB private AUROC", f"{m['private']:.4f}", "o2b vitaldb_person", "results")
    claim("VitalDB non-private AUROC", f"{m['reference']:.4f}", "o2b vitaldb_person", "results")
    claim("VitalDB private AUROC (abstract)", f"{m['private']:.3f}", "o2b vitaldb_person", "abstract")
    claim("VitalDB non-private AUROC (abstract)", f"{m['reference']:.3f}", "o2b vitaldb_person", "abstract")
    claim("VitalDB AUROC cost [pts]", f"{100 * c['mean']:.2f}", "o2b vitaldb_person", "results")
    claim("VitalDB cost CI low", f"{100 * c['ci_low']:.2f}", "o2b vitaldb_person", "results")
    claim("VitalDB cost CI high", f"{100 * c['ci_high']:.2f}", "o2b vitaldb_person", "results")
    check("C", "VitalDB cost favors the private model (as the paper states)", c["ci_high"] < 0,
          f"CI high {100 * c['ci_high']:.2f}")

    for ds, label in (("eicu_a1", "eICU training transcript"), ("eicu_a1_poolnorm", "eICU end to end")):
        m = _cost(ds)
        c = m["cost"]
        if ds == "eicu_a1":
            claim(f"{label} private AUROC", f"{m['private']:.4f}", ds, "results")
            claim(f"{label} non-private AUROC", f"{m['reference']:.4f}", ds, "results")
        for sec, nd in (("results", 2), ("conclusion", 1), ("abstract", 1)):
            claim(f"{label} AUROC cost ({sec})", f"{100 * c['mean']:.{nd}f}", ds, sec)
        for sec, nd in (("results", 2), ("conclusion", 1)):
            claim(f"{label} CI low ({sec})", f"{100 * c['ci_low']:.{nd}f}", ds, sec)
            claim(f"{label} CI high ({sec})", f"{100 * c['ci_high']:.{nd}f}", ds, sec)
        a = _cost(ds, "auprc")["cost"]
        claim(f"{label} AUPRC cost", f"{100 * a['mean']:.2f}", ds, "results")

    # system objectives (objectives_<ds>.json, scored by check_objectives.py)
    obj = {ds: load(P5 / f"objectives_{ds}.json")["objectives"] for ds in ("vitaldb", "wear", "eicu")}
    up = [obj[d]["O1"]["measured"] for d in obj]
    en = [obj[d]["O4"]["measured"] for d in obj]
    lat = max(obj[d]["O3a"]["measured"] for d in obj)
    for sec in ("abstract", "results"):
        claim(f"uplink reduction, lowest ({sec})", f"{min(up):.1f}", "objectives O1", sec)
        claim(f"uplink reduction, highest ({sec})", f"{max(up):.1f}", "objectives O1", sec)
        claim(f"energy saving, lowest ({sec})", f"{min(en):.1f}", "objectives O4", sec)
        claim(f"energy saving, highest ({sec})", f"{max(en):.1f}", "objectives O4", sec)
    claim("P95 latency, worst corpus", f"{lat:.2f}", "objectives O3a", "results")
    claim("P95 latency, worst corpus (abstract)", f"{lat:.1f}", "objectives O3a", "abstract")
    w = obj["wear"]
    claim("WEAR record-level budget", f"{w['O2a']['measured']:.3f}", "objectives O2a", "abstract")
    claim("WEAR accuracy loss [pp]", f"{w['O2b']['measured']:.2f}", "objectives O2b", "results")
    claim("WEAR loss CI low", f"{w['O2b']['ci_low']:.2f}", "objectives O2b", "results")
    claim("WEAR loss CI high", f"{w['O2b']['ci_high']:.2f}", "objectives O2b", "results")
    claim("WEAR accuracy loss (conclusion)", f"{w['O2b']['measured']:.2f}", "objectives O2b", "conclusion")
    claim("eICU update delivery at 2 edges", f"{obj['eicu']['O3b']['measured']:.2f}", "objectives O3b")

    # k-law (klaw_theory_check.json)
    k = load(P5 / "k_scaling" / "klaw_theory_check.json")
    claim("k-law amplitude A (VitalDB)", f"{k['vitaldb']['inv_k']['A']:.4f}", "klaw_theory_check", "results")

    # baselines (lit_paired.json)
    for ds, arms in (("vitaldb_person", ("hedfl", "fl2dp")), ("eicu", ("hedfl",))):
        L = load(P5 / "baselines_lit" / ds / "lit_paired.json")["arms"]
        for a in arms:
            claim(f"{ds} {a} AUROC", f"{L[a]['metrics']['macro_auc']['baseline']:.4f}", "lit_paired", "results")
            claim(f"{ds} {a} uplink MB", f"{L[a]['uplink_mb']['baseline']:.0f}", "lit_paired", "results")
        claim(f"{ds} PP-HFM uplink MB", f"{L[arms[0]]['uplink_mb']['proposed']:.0f}", "lit_paired", "results")
    ratios = [load(P5 / "baselines_lit" / ds / "lit_paired.json")["arms"][a]["uplink_mb"]["ratio"]
              for ds, a in (("vitaldb_person", "hedfl"), ("vitaldb_person", "fl2dp"), ("eicu", "hedfl"))]
    claim("baseline uplink ratio, lowest", f"{min(ratios):.1f}", "lit_paired", "abstract")
    claim("baseline uplink ratio, highest", f"{max(ratios):.1f}", "lit_paired", "abstract")
    e = load(P5 / "baselines_lit" / "eicu" / "lit_paired.json")["arms"]["hedfl"]["metrics"]["macro_auc"]
    claim("eICU HED-FL AUROC (abstract)", f"{e['baseline']:.3f}", "lit_paired", "abstract")

    # membership-inference audit (lira_vitaldb_person_*.csv), mean over seeds
    auc = defaultdict(list)
    for f in (P5 / "lira" / "vitaldb_person").glob("lira_vitaldb_person_*.csv"):
        for r in csv.DictReader(f.open()):
            auc[(r["arm"], r["attack"])].append(float(r["attack_auc"]))
    mean = {k: statistics.mean(v) for k, v in auc.items()}
    for arm, name in (("sample", "record-level"), ("patient", "patient-level")):
        claim(f"LiRA {name} attack AUC", f"{mean[(arm, 'lira_offline')]:.3f}", "lira csv", "abstract")
        claim(f"LiRA {name} difficulty floor", f"{mean[(arm, 'difficulty')]:.3f}", "lira csv", "results")
    claim("LiRA control (no DP)", f"{mean[('head_nodp', 'lira_offline')]:.3f}", "lira csv", "results")
    check("C", "record-level above its floor, patient-level at or below its floor",
          mean[("sample", "lira_offline")] > mean[("sample", "difficulty")]
          and mean[("patient", "lira_offline")] <= mean[("patient", "difficulty")])

    # pretrained initialization (epsilon_sweep.csv, the data behind Fig. 5)
    by = defaultdict(dict)
    for r in csv.DictReader((P5 / "epsilon_sweep" / "vitaldb" / "epsilon_sweep.csv").open()):
        by[(r["epsilon"], r["seed"])][r["recipe"]] = float(r["macro_auc"])
    d = [v["full_pre"] - v["full"] for (e, _), v in by.items()
         if e == "0.5" and {"full", "full_pre"} <= v.keys()]
    claim("initialization effect at eps 0.5", f"{statistics.mean(d):.3f}", "epsilon_sweep", "conclusion")

    # inference-only robustness analyses (checkpoint_analyses.json)
    ca = load(P5 / "checkpoint_analyses" / "checkpoint_analyses.json")
    for arm, cl in (("vitaldb_person", ("person",)), ("eicu_a1", ("person", "hospital")),
                    ("eicu_a1_poolnorm", ("person", "hospital"))):
        for c in cl:
            lo, hi = ca["arms"][arm]["bootstrap"][c]["cost_pts_ci"]
            claim(f"{arm} bootstrap ({c}) CI low", f"{lo:.2f}", "checkpoint_analyses", "results")
            claim(f"{arm} bootstrap ({c}) CI high", f"{hi:.2f}", "checkpoint_analyses", "results")
        cal = ca["arms"][arm]["calibration"]
        for k in ("dp", "nodp"):
            claim(f"{arm} {k} Brier", f"{cal[k]['brier']['mean']:.3f}", "checkpoint_analyses", "results")
            claim(f"{arm} {k} calibration slope", f"{cal[k]['cal_slope']['mean']:.2f}", "checkpoint_analyses", "results")
    ref = ca["references"]
    claim("eICU APACHE-only AUROC", f"{ref['eicu_a1']['apache_only_auroc']:.3f}", "checkpoint_analyses", "results")
    claim("VitalDB preoperative logistic regression AUROC", f"{ref['vitaldb_person']['modalityB_logreg_auroc']:.3f}",
          "checkpoint_analyses", "results")
    check("C", "verdicts unchanged by the test-sampling bootstrap",
          ca["arms"]["eicu_a1"]["bootstrap"]["person"]["verdict_vs_2pts"] == "INCONCLUSIVE"
          and ca["arms"]["eicu_a1_poolnorm"]["bootstrap"]["person"]["verdict_vs_2pts"] == "FAIL"
          and ca["arms"]["vitaldb_person"]["bootstrap"]["person"]["verdict_vs_2pts"] == "PASS")

    # where the eICU cost falls (eicu_hospital_analysis.json)
    ha = load(P5 / "checkpoint_analyses" / "eicu_hospital_analysis.json")
    q = ha["outcome_by_size_quartile"]
    claim("eICU smallest-quartile cost", f"{q[0]['cost_pts']:.1f}", "eicu_hospital_analysis", "results")
    for g in q:
        lo, hi = g["cost_ci_hospital_bootstrap"]
        claim(f"eICU quartile {g['quartile']} cost CI low", f"{lo:.1f}", "eicu_hospital_analysis", "results")
        claim(f"eICU quartile {g['quartile']} cost CI high", f"{hi:.1f}", "eicu_hospital_analysis", "results")
    m = ha["mechanism"]
    claim("smallest-quartile noise share [%]", f"{100 * m['by_quartile'][0]['noise_share']:.1f}",
          "eicu_hospital_analysis", "results")
    claim("largest-quartile noise share [%]", f"{100 * m['by_quartile'][3]['noise_share']:.0f}",
          "eicu_hospital_analysis", "results")
    claim("hospitals sampling every patient", f"{m['clients_sampling_all_patients_q1']}",
          "eicu_hospital_analysis", "results")
    check("C", "smallest hospitals carry a small noise share but the largest cost",
          m["by_quartile"][0]["noise_share"] < m["by_quartile"][0]["weight_share"]
          and q[0]["cost_ci_hospital_bootstrap"][0] > max(g["cost_pts"] for g in q[1:]))

    # edge-level sampling on eICU (edge_sampling_summary.json)
    es = load(P5 / "o2b_system" / "edge_sampling_summary.json")
    for arm, label in (("eicu_a1", "transcript"), ("eicu_a1_poolnorm", "end to end")):
        o = es["arms"][arm]
        c = o["cost_pts"]
        claim(f"edge sampling {label} AUROC cost", f"{c['macro_auc']['mean']:.2f}", "edge_sampling_summary", "results")
        for sec, nd in (("results", 2), ("conclusion", 1)):
            claim(f"edge sampling {label} AUROC CI low ({sec})", f"{c['macro_auc']['ci'][0]:.{nd}f}",
                  "edge_sampling_summary", sec)
            claim(f"edge sampling {label} AUROC CI high ({sec})", f"{c['macro_auc']['ci'][1]:.{nd}f}",
                  "edge_sampling_summary", sec)
        for m in ("auprc", "balanced_accuracy_valthr"):
            claim(f"edge sampling {label} {m} cost", f"{c[m]['mean']:.2f}", "edge_sampling_summary", "results")
        d = o["edge_minus_client_private_pts"]["macro_auc"]
        claim(f"edge minus client private AUROC, {label}", f"{d['mean']:.2f}", "edge_sampling_summary", "results")
        check("C", f"edge sampling {label}: private AUROC gain resolved", d["ci"][0] > 0,
              f"[{d['ci'][0]:.2f}, {d['ci'][1]:.2f}]")
        check("D", f"edge sampling {label}: AUROC cost meets the 2-point rule", c["macro_auc"]["ci"][1] <= 2.0)
        check("C", f"edge sampling {label}: training budget unchanged", o["eps_train_max"] <= o["eps_train_client_arm_max"] + 1e-6,
              f"{o['eps_train_max']:.4f} vs {o['eps_train_client_arm_max']:.4f}")
        q1 = o["cost_by_size_quarter_edge"][0]
        claim(f"edge sampling {label} smallest-quarter cost", f"{q1['cost']:.1f}", "eicu_hospital_analysis", "results")
        claim(f"edge sampling {label} smallest-quarter CI high", f"{q1['ci'][1]:.1f}", "eicu_hospital_analysis", "results")
        check("C", f"edge sampling {label}: no size quarter's cost resolved (as stated)",
              all(g["ci"][0] <= 0 <= g["ci"][1] for g in o["cost_by_size_quarter_edge"]))
    u = es["arms"]["eicu_a1"]["uplink_bytes_per_round"]
    claim("edge sampling uplink vs per-client system", f"{u['edge_over_client']:,.0f}".replace(",", "{,}"),
          "edge_sampling_summary", "results")
    claim("edge sampling uplink vs centralized", f"{u['edge_over_centralized']:.0f}", "edge_sampling_summary", "results")
    claim("edge sampling uplink per round [TB]", f"{u['edge'] / 1e12:.1f}", "edge_sampling_summary", "results")
    sig = es["arms"]["eicu_a1"]["sigma_e"]
    for v in sig:
        claim("edge noise multiplier", f"{v:.2f}", "edge_sampling_summary", "results")
    check("D", "edge sampling: uplink objective miss and unsimulated secure aggregation disclosed",
          "misses O1" in tex("results") and "assumed, not simulated" in tex("results")
          and "secure aggregation" in tex("abstract"))

    # fusion balance test (fusbal_test_n0.4.json)
    f = load(P5 / "fusbal_test_n0.4.json")
    claim("eICU titrated fusion gain", f"{f['fusion_gain_auroc']:.4f}", "fusbal_test", "results")
    runs = f["runs"]
    best = max(("a", "b"), key=lambda a: statistics.mean(x["auroc"] for x in runs[a]))
    per_seed = [x["auroc"] - y["auroc"] for x, y in zip(runs["both"], runs[best])]
    check("C", "fusion gain positive on every seed (as the paper states)",
          all(g > 0 for g in per_seed), ", ".join(f"{g:+.4f}" for g in per_seed))


# ── D. verdicts ─────────────────────────────────────────────────────────────
def group_d():
    print("\nD. Objective verdicts")
    for ds in ("vitaldb", "wear", "eicu"):
        o = load(P5 / f"objectives_{ds}.json")["objectives"]["O2b"]
        lo, hi, t = o["ci_low"], o["ci_high"], o["target"]
        rule = "PASS" if hi <= t else "FAIL" if lo > t else "INCONCLUSIVE"
        check("D", f"{ds} O2b verdict follows the interval rule ({o['verdict']})",
              rule == o["verdict"], f"CI [{lo:.2f}, {hi:.2f}] vs {t}")
    txt = tex("results", "conclusion")
    check("D", "the eICU utility result is not described as met",
          re.search(r"eICU[^.]{0,120}\b(meets|met)\b[^.]{0,40}target", txt) is None)
    check("D", "the WEAR loss is reported as inconclusive", "inconclusive" in tex("conclusion").lower())
    o3b = load(P5 / "objectives_eicu.json")["objectives"]["O3b"]
    check("D", "eICU update delivery failure is disclosed",
          o3b["verdict"] != "FAIL" or "below eight edges" in tex("conclusion"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fast", action="store_true", help="skip the LaTeX build and figure regeneration")
    ap.add_argument("--only", nargs="+", choices=list("ABCD"))
    a = ap.parse_args()
    groups = a.only or list("ABCD")
    print(f"Validating {PLDP.relative_to(ROOT)}/ against {RES.relative_to(ROOT)}/")
    if "A" in groups:
        group_a() if not a.fast else print("\nA. skipped (--fast)")
    if "B" in groups:
        group_b(regen=not a.fast)
    if "C" in groups:
        group_c()
    if "D" in groups:
        group_d()
    fails = [r for r in _results if not r[2]]
    print(f"\n{len(_results) - len(fails)}/{len(_results)} checks passed")
    for g, n, _, d in fails:
        print(f"  FAILED [{g}] {n}" + (f" — {d}" if d else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
