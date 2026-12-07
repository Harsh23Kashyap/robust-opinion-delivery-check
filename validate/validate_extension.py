"""Independent validator for the sealed extension run (seeds 42 to 47).

Reads only raw outputs (results/extension/seed-*.json, receipts, progress.jsonl), the reported
summaries (results/extension-summary.json, results/extension-run.json) and PROTOCOL.md. It does not
import the producer code. It recomputes the primary endpoint and every reported count, checks
identities, the cohort split and file hashes, and runs planted corruptions that must be rejected.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T975_DF5 = 2.570581835636314  # t.ppf(0.975, 5) from scipy 1.16.2 in the locked environment
EXACT = 0.0
TOL_CLOSED_FORM = 1e-9   # PROTOCOL.md, Validation scope
TOL_ORDER = 1e-9         # PROTOCOL.md, Analysis plan (ordering violations)
TOL_IDENTITY = 1e-12     # worst case never exceeds the no-noise value; monotone in gamma
REL = 1e-12              # recomputed means and sds against the reported summary


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def protocol_constants(pkg=PKG):
    text = open(os.path.join(pkg, "PROTOCOL.md"), encoding="utf-8").read()
    lo, hi = map(int, re.search(r"draws with seeds (\d+) to (\d+)", text).groups())
    dev = [int(x) for x in re.findall(r"\d+", re.search(r"Development slice[^:]*: seeds ([\d, and]+) at", text).group(1))]
    nodes, edges = (int(x.replace(",", "")) for x in re.search(r"giving ([\d,]+) nodes and ([\d,]+) edges", text).groups())
    grid_txt = re.search(r"Grid: gamma in \{([^}]*)\}", text).group(1)
    grid = [float(x.replace(",", "")) for x in re.split(r",\s+", grid_txt)]
    margin = float(re.search(r"Numerical target: below (\d+\.\d+)", text).group(1))
    stops = {int(x) for x in re.findall(r"\d+", re.search(r"stop code outside \{([\d, ]+)\}", text).group(1))}
    sha = re.search(r"sha256 ([0-9a-f]{64})", text).group(1)
    return {"cohort": list(range(lo, hi + 1)), "dev": dev, "n": nodes, "edges": edges, "grid": grid,
            "margin": margin, "ok_stops": stops, "input_sha256": sha}


def load_run(run_dir, pkg=PKG):
    """Seed records, receipts, progress lines and file hashes of one run directory."""
    full = os.path.join(pkg, run_dir)
    records, hashes, receipts = {}, {}, {}
    for name in sorted(os.listdir(full)):
        m = re.fullmatch(r"seed-(\d+)\.json", name)
        if m:
            path = os.path.join(full, name)
            records[int(m.group(1))] = json.load(open(path))
            hashes[f"{run_dir}/{name}"] = sha256(path)
    rdir = os.path.join(full, "receipts")
    for name in sorted(os.listdir(rdir)) if os.path.isdir(rdir) else []:
        m = re.fullmatch(r"seed-(\d+)\.json\.gz", name)
        if m:
            receipts[int(m.group(1))] = json.loads(gzip.open(os.path.join(rdir, name)).read())
    progress = []
    ppath = os.path.join(full, "progress.jsonl")
    if os.path.exists(ppath):
        progress = [json.loads(line) for line in open(ppath) if line.strip()]
    return {"run_dir": run_dir, "records": records, "receipts": receipts, "progress": progress, "hashes": hashes}


def cells(records):
    return [(seed, c) for seed in sorted(records) for c in records[seed]["cells"]]


def decide(per_draw_max, all_gaps, margin):
    """PROTOCOL.md decision rules: equivalence, loss or inconclusive."""
    mean = statistics.fmean(per_draw_max)
    sd = statistics.stdev(per_draw_max) if len(per_draw_max) > 1 else float("nan")
    half = T975_DF5 * sd / math.sqrt(len(per_draw_max))
    if all(g < margin for g in all_gaps):
        decision = "equivalence"
    elif mean - half > margin:
        decision = "loss"
    else:
        decision = "inconclusive"
    return decision, mean, sd, half


def recompute(records, proto):
    margin = proto["margin"]
    allc = cells(records)
    seeds = sorted(records)
    gaps = [c["robust"] - c["realized"] for _, c in allc]
    per_draw = [max(c["robust"] - c["realized"] for c in records[s]["cells"]) for s in seeds]
    decision, mean, sd, half = decide(per_draw, gaps, margin)
    neg = [(s, c) for s, c in allc if c["robust"] - c["realized"] < 0]
    ordering = [(s, c["grid_index"]) for s, c in allc if c["robust"] < max(c["nominal"], c["initial"]) - TOL_ORDER]
    bad_stop = [(s, c["grid_index"]) for s, c in allc if c["step2"]["lsmr_istop"] not in proto["ok_stops"]]
    iters = [c["step2"]["lsmr_iterations"] for _, c in allc]
    ratios = [records[s]["mechanism"]["l1_error_at_tight_tol"] / records[s]["mechanism"]["l1_error_at_step2_tol"] for s in seeds]
    tenfold = sum(r <= 0.1 for r in ratios)
    loss = [(c["robust"] - c["perturbed"], s, c["gamma"]) for s, c in allc]
    resid = max((c["realized_residual"], s, c["gamma"]) for s, c in allc)
    last = len(proto["grid"]) - 1
    top = [records[s]["cells"][last] for s in seeds]
    margins = [c["robust"] - max(c["nominal"], c["initial"]) for c in top]
    return {
        "cells": len(allc), "draws": len(seeds),
        "primary_endpoint": max(gaps), "min_cell_gap": min(gaps), "per_draw_max_gap": per_draw,
        "mean_per_draw_max_gap": mean, "sd_per_draw_max_gap": sd, "ci95_half_width": half,
        "decision": decision, "discordant_cells": sum(g >= margin for g in gaps),
        "negative_gaps": len(neg), "negative_gap_locations": sorted({(c["gamma"], c["support"]) for _, c in neg}),
        "ordering_violations": len(ordering), "lsmr_stop_outside_allowed": len(bad_stop),
        "lsmr_iterations_range": [min(iters), max(iters)],
        "mechanism_ratios": ratios, "mechanism_tenfold_drops": tenfold,
        "mechanism_attribution": "LSMR tolerance" if tenfold >= 5 else "equilibrium solve",
        "max_realized_l1_error": max(c["realized_l1_error"] for _, c in allc),
        "max_implementation_noise_loss": max(loss)[0], "max_implementation_noise_loss_gamma": max(loss)[2],
        "max_realized_residual": resid[0], "max_realized_residual_at": {"seed": resid[1], "gamma": resid[2]},
        "robust_beats_best_baseline_at_last_gamma": sum(m > 0 for m in margins),
        "robust_minus_best_baseline_at_last_gamma_range": [min(margins), max(margins)],
    }


def run_checks(run, proto, summary, run_record, pkg=PKG):
    out = []

    def check(name, ok, detail="", kind="semantic"):
        out.append({"name": name, "ok": bool(ok), "detail": detail, "kind": kind})

    records = run["records"]
    seeds = sorted(records)
    check("cohort membership is seeds 42 to 47", seeds == proto["cohort"], f"seeds {seeds}")
    check("no development seed in the cohort", not set(seeds) & set(proto["dev"]), f"dev seeds {proto['dev']}")
    check("seed field matches file name", all(records[s].get("seed") == s for s in seeds))
    check("graph identity n and edges", all(records[s].get("n") == proto["n"] and records[s].get("edges") == proto["edges"] for s in seeds),
          f"expected {proto['n']} nodes, {proto['edges']} edges")
    check("run settings (step2 tol 1e-6, perturbation 0.01, mechanism tol 1e-10)",
          all(records[s].get("step2_tol") == 1e-6 and records[s].get("perturbation") == 0.01
              and records[s]["mechanism"].get("tolerance") == 1e-10 for s in seeds))
    structure = all(len(records[s]["cells"]) == len(proto["grid"]) and
                    all(c["grid_index"] == i and abs(c["gamma"] - proto["grid"][i]) <= 5e-5
                        and isinstance(c["support"], int) and 1 <= c["support"] <= proto["n"]
                        for i, c in enumerate(records[s]["cells"])) for s in seeds)
    check("8 cells per draw, in grid order, gamma on the protocol grid", structure)
    check("gamma grid identical across draws", len({tuple(c["gamma"] for c in records[s]["cells"]) for s in seeds}) == 1)
    allc = cells(records)
    d_gap = max(abs(c["gap"] - (c["robust"] - c["realized"])) for _, c in allc)
    check("gap equals robust minus realized", d_gap <= EXACT, f"largest difference {d_gap:.3g}")
    d_cf = max(abs(c["robust"] - c["robust_closed_form"]) for _, c in allc)
    check("robust agrees with robust_closed_form within 1e-9", d_cf <= TOL_CLOSED_FORM, f"largest difference {d_cf:.3g}")
    check("gamma 0 identity: robust equals robust_n", all(abs(c["robust"] - c["robust_n"]) <= TOL_IDENTITY for _, c in allc if c["gamma"] == 0.0))
    check("worst case never above the no-noise value (robust <= robust_n)", all(c["robust"] <= c["robust_n"] + TOL_IDENTITY for _, c in allc))
    mono = all(all(a[k] >= b[k] - TOL_IDENTITY for a, b in zip(records[s]["cells"], records[s]["cells"][1:]))
               for s in seeds for k in ("robust", "nominal", "initial"))
    check("robust, nominal and initial non-increasing in gamma", mono)
    check("worst-case values in [0, 1]", all(0.0 <= c[k] <= 1.0 for _, c in allc for k in ("robust", "realized", "nominal", "initial", "perturbed")))

    rc = recompute(records, proto)
    prim = summary["primary"]
    check("primary endpoint below the 0.005 target", rc["primary_endpoint"] < proto["margin"], f"{rc['primary_endpoint']:.6g}")
    check("primary endpoint equals summary and run record", rc["primary_endpoint"] == prim["max_cell_gap"] == run_record["primary"]["max_cell_gap"],
          f"recomputed {rc['primary_endpoint']!r}")
    check("min cell gap equals summary", rc["min_cell_gap"] == prim["min_cell_gap"], f"{rc['min_cell_gap']!r}")
    check("per-draw maxima equal summary", rc["per_draw_max_gap"] == prim["per_seed_max_gap"])
    stdout_max = {s: json.loads(run["receipts"][s]["stdout"].strip().splitlines()[-1])["max_gap"] for s in seeds if s in run["receipts"]}
    check("per-draw maxima equal the worker stdout kept in each receipt", [stdout_max.get(s) for s in seeds] == rc["per_draw_max_gap"], kind="record")
    check("mean of per-draw maxima equals summary", math.isclose(rc["mean_per_draw_max_gap"], prim["mean_per_seed_max_gap"], rel_tol=REL),
          f"mean {rc['mean_per_draw_max_gap']:.4g}")
    rel_half = abs(rc["ci95_half_width"] - prim["ci95_half_width"]) / prim["ci95_half_width"]
    check("95% t half-width equals summary", rel_half <= REL,
          f"recomputed {rc['ci95_half_width']!r} with t = {T975_DF5!r}; relative difference {rel_half:.2g}")
    check("decision equals summary and run record", rc["decision"] == prim["decision"] == run_record["primary"]["decision"], rc["decision"])
    check("discordant count equals run record", rc["discordant_cells"] == run_record["primary"]["discordant_cells"], f"{rc['discordant_cells']} of {rc['cells']}")
    check("cell and draw counts equal run record", rc["cells"] == run_record["primary"]["cells"] and rc["draws"] == run_record["primary"]["draws"])
    check("ordering violations equal summary", rc["ordering_violations"] == len(summary["ordering_violations"]), f"{rc['ordering_violations']} of {rc['cells']}")
    check("LSMR stop codes outside the allowed set equal summary", rc["lsmr_stop_outside_allowed"] == len(summary["lsmr_not_converged"]),
          f"{rc['lsmr_stop_outside_allowed']} of {rc['cells']}")
    mech_ok = all(records[s]["mechanism"]["grid_index"] == max(records[s]["cells"], key=lambda c: c["realized_l1_error"])["grid_index"]
                  and records[s]["mechanism"]["l1_error_at_step2_tol"] == max(c["realized_l1_error"] for c in records[s]["cells"]) for s in seeds)
    check("mechanism check ran at each draw's largest L1 error", mech_ok)
    check("mechanism ratios and tenfold count equal summary",
          len(rc["mechanism_ratios"]) == len(summary["mechanism"]["ratios"])
          and all(math.isclose(a, b, rel_tol=REL) for a, b in zip(rc["mechanism_ratios"], summary["mechanism"]["ratios"]))
          and rc["mechanism_tenfold_drops"] == summary["mechanism"]["seeds_with_tenfold_drop"],
          f"{rc['mechanism_tenfold_drops']} of {rc['draws']}; attribution {rc['mechanism_attribution']}")
    check("largest L1 error equals summary", rc["max_realized_l1_error"] == summary["max_realized_l1_error"])
    check("largest equilibrium residual equals summary", rc["max_realized_residual"] == summary["max_equilibrium_residual"],
          f"{rc['max_realized_residual']:.3g} at {rc['max_realized_residual_at']}")
    pp_ok, worst_rel = True, 0.0
    for i, pt in enumerate(summary["per_point"]):
        col = [records[s]["cells"][i] for s in seeds]
        for k in ("robust", "robust_n", "nominal", "initial", "realized", "gap", "perturbed"):
            vals = [c[k] for c in col]
            for stat, val in (("mean", statistics.fmean(vals)), ("sd", statistics.stdev(vals))):
                ref = pt[k][stat]
                worst_rel = max(worst_rel, abs(val - ref) / max(abs(ref), 1e-300))
                pp_ok &= math.isclose(val, ref, rel_tol=REL, abs_tol=1e-18)
        losses = [c["robust"] - c["perturbed"] for c in col]
        pp_ok &= math.isclose(max(losses), pt["perturbation_loss"]["max"], rel_tol=REL, abs_tol=1e-18)
        pp_ok &= [c["support"] for c in col] == pt["support"] and [c["case"] for c in col] == pt["case"]
        pp_ok &= pt["grid_index"] == i and pt["gamma"] == col[0]["gamma"]
    check("per-point means, sds, losses, supports and cases equal summary", pp_ok and len(summary["per_point"]) == len(proto["grid"]),
          f"largest relative difference {worst_rel:.3g}")
    lv_ok = all(lv["ok"] == (abs(statistics.fmean(records[s]["cells"][lv["grid_index"]][lv["curve"]] for s in seeds) - lv["reading"]) <= lv["allowed"])
                and lv["ok"] for lv in summary["baseline_tolerance"]["levels"])
    check("baseline levels within the stated tolerance", lv_ok, f"{len(summary['baseline_tolerance']['levels'])} levels")
    check("summary lists the same seeds and grid", summary["seeds"] == seeds and summary["grid"] == [c["gamma"] for c in records[seeds[0]]["cells"]])

    rec_ok = all(s in run["receipts"] and run["receipts"][s]["returncode"] == 0 and not run["receipts"][s]["timed_out"]
                 and run["receipts"][s]["cmd"][-3:] == [str(s), "--out", os.path.join(pkg, run["run_dir"], f"seed-{s:02d}.json")]
                 for s in seeds) and len(run["receipts"]) == len(seeds)
    check("one clean receipt per draw, naming its seed and output", rec_ok, kind="record")
    prog = [p for p in run["progress"] if "seed" in p]
    check("progress log: every draw exited 0, in seed order", [p["seed"] for p in prog] == seeds and all(p["returncode"] == 0 for p in prog), kind="record")
    hash_ok = run["hashes"] == summary["inputs"]
    check("seed-file sha256 equal the hashes the summary recorded", hash_ok, f"{len(run['hashes'])} files", kind="hash")
    return out, rc


def corruption_tests(run, proto, summary, run_record):
    tests = []

    def trial(name, mutate):
        r, s, rr = copy.deepcopy(run), copy.deepcopy(summary), copy.deepcopy(run_record)
        mutate(r, s, rr)
        try:
            checks, _ = run_checks(r, proto, s, rr)
            failed = [c["name"] for c in checks if not c["ok"]]
        except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as exc:
            failed = [f"validator raised {type(exc).__name__}"]
        semantic = [f for f in failed if not f.startswith("seed-file sha256")]
        tests.append({"name": name, "rejected": bool(failed), "rejected_without_hash_check": bool(semantic), "failed_checks": failed})

    def rec(r, seed):
        return r["records"][seed]

    def swap_cells(r, s, rr):
        c = rec(r, 44)["cells"]
        c[2], c[5] = c[5], c[2]

    def swap_draws(r, s, rr):
        rec(r, 43)["cells"], rec(r, 46)["cells"] = rec(r, 46)["cells"], rec(r, 43)["cells"]

    def bump_robust(r, s, rr):
        rec(r, 45)["cells"][3]["robust"] += 0.01

    def set_gap(r, s, rr):
        rec(r, 42)["cells"][6]["gap"] = 0.006

    def consistent_loss(r, s, rr):
        c = rec(r, 47)["cells"][4]
        c["realized"] -= 0.01
        c["gap"] = c["robust"] - c["realized"]

    def tiny_change(r, s, rr):
        c = rec(r, 43)["cells"][5]
        c["realized"] += 1e-7
        c["gap"] = c["robust"] - c["realized"]

    def drop_draw(r, s, rr):
        del r["records"][47]

    def swap_in_dev(r, s, rr):
        dev = json.load(open(os.path.join(PKG, "results", "dev", "seed-01.json")))
        del r["records"][45]
        r["records"][1] = dev

    def add_dev(r, s, rr):
        r["records"][0] = json.load(open(os.path.join(PKG, "results", "dev", "seed-00.json")))

    def flip_decision(r, s, rr):
        s["primary"]["decision"] = "loss"

    def flip_case(r, s, rr):
        rec(r, 46)["cells"][2]["case"] = "flipped"

    def flip_stop(r, s, rr):
        rec(r, 44)["cells"][1]["step2"]["lsmr_istop"] = 7

    def flip_seed(r, s, rr):
        rec(r, 42)["seed"] = 48

    for name, fn in [("reorder: swap cells 2 and 5 of seed 44", swap_cells),
                     ("reorder: swap the cell lists of seeds 43 and 46", swap_draws),
                     ("score change: robust +0.01 at seed 45, grid point 3", bump_robust),
                     ("score change: gap set to 0.006 at seed 42, grid point 6", set_gap),
                     ("score change kept consistent: realized -0.01 and gap recomputed at seed 47, grid point 4", consistent_loss),
                     ("score change kept consistent: realized +1e-7 and gap recomputed at seed 43, grid point 5", tiny_change),
                     ("membership change: drop seed 47", drop_draw),
                     ("membership change: replace seed 45 with development seed 1", swap_in_dev),
                     ("membership change: add development seed 0", add_dev),
                     ("label flip: decision equivalence to loss in the summary", flip_decision),
                     ("label flip: case label of seed 46, grid point 2", flip_case),
                     ("label flip: LSMR stop code 1 to 7 at seed 44, grid point 1", flip_stop),
                     ("label flip: seed field 42 to 48", flip_seed)]:
        trial(name, fn)
    return tests


def main():
    proto = protocol_constants()
    run = load_run("results/extension")
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    run_record = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
    checks, rc = run_checks(run, proto, summary, run_record)
    tests = corruption_tests(run, proto, summary, run_record)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    inputs = dict(run["hashes"])
    for rel in ("results/extension-summary.json", "results/extension-run.json", "results/extension/progress.jsonl", "PROTOCOL.md"):
        inputs[rel] = sha256(os.path.join(PKG, rel))
    for s in sorted(run["receipts"]):
        rel = f"results/extension/receipts/seed-{s:02d}.json.gz"
        inputs[rel] = sha256(os.path.join(PKG, rel))
    rc["negative_gap_locations"] = [{"gamma": g, "support": k} for g, k in rc["negative_gap_locations"]]
    record = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed,
              "protocol_constants": {**proto, "ok_stops": sorted(proto["ok_stops"])},
              "checks": checks, "corruption_tests": tests, "recomputed": rc,
              "not_checked": "The FJ systems are not re-solved: the seed files store scalars, not the 32,223-entry vectors (PROTOCOL.md, Validation scope)."}
    out = os.path.join(PKG, "results", "extension-validation.json")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": passed, "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests),
                      "rejected_without_hash_check": sum(t["rejected_without_hash_check"] for t in tests),
                      "primary_endpoint": rc["primary_endpoint"], "decision": rc["decision"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
