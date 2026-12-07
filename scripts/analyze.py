"""Summarize one run directory (results/<run>/seed-*.json) into results/<run>-summary.json; never overwrites."""
import glob
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

MARGIN = 0.005
ORDER_SLACK = 1e-9
LSMR_OK = {0, 1, 2, 4, 5}
# Plot readings from BASELINE_FIDELITY.md: (curve, grid index, reading, allowed distance).
BASELINE_LEVELS = [
    ("robust", 0, 1.00, 0.05), ("robust", 4, 0.95, 0.05), ("robust", 5, 0.88, 0.05),
    ("robust", 6, 0.73, 0.05), ("robust", 7, 0.70, 0.05),
    ("nominal", 2, 0.52, 0.10), ("nominal", 3, 0.52, 0.10), ("nominal", 4, 0.52, 0.10),
    ("nominal", 5, 0.52, 0.10), ("nominal", 6, 0.52, 0.10), ("nominal", 7, 0.52, 0.10),
    ("initial", 0, 0.50, 0.05), ("initial", 7, 0.28, 0.05),
    ("robust_n", 6, 0.86, 0.05), ("robust_n", 7, 1.00, 0.05),
]
CURVES = ("robust", "robust_n", "nominal", "initial", "realized", "gap", "perturbed")


def summarize(records):
    seeds = [r["seed"] for r in records]
    grid = [c["gamma"] for c in records[0]["cells"]]
    per_point = []
    for i, gamma in enumerate(grid):
        row = {"grid_index": i, "gamma": gamma}
        for key in CURVES:
            vals = np.array([r["cells"][i][key] for r in records])
            row[key] = {"mean": float(vals.mean()), "sd": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0}
        loss = np.array([r["cells"][i]["robust"] - r["cells"][i]["perturbed"] for r in records])
        row["perturbation_loss"] = {"mean": float(loss.mean()), "max": float(loss.max())}
        row["support"] = [r["cells"][i]["support"] for r in records]
        row["case"] = [r["cells"][i]["case"] for r in records]
        per_point.append(row)
    cells = [c for r in records for c in r["cells"]]
    order_violations = [(r["seed"], c["grid_index"]) for r in records for c in r["cells"]
                        if c["robust"] < c["nominal"] - ORDER_SLACK or c["robust"] < c["initial"] - ORDER_SLACK]
    seed_max = np.array([max(c["gap"] for c in r["cells"]) for r in records])
    k = len(seed_max)
    if k > 1:
        half = float(stats.t.ppf(0.975, k - 1) * seed_max.std(ddof=1) / np.sqrt(k))
    else:
        half = float("inf")
    mean_gap = float(seed_max.mean())
    max_cell = float(max(c["gap"] for c in cells))
    if max_cell < MARGIN:
        decision = "equivalence"
    elif mean_gap - half > MARGIN:
        decision = "loss"
    else:
        decision = "inconclusive"
    ratios = [r["mechanism"]["l1_error_at_tight_tol"] / r["mechanism"]["l1_error_at_step2_tol"]
              if r["mechanism"]["l1_error_at_step2_tol"] > 0 else 0.0 for r in records]
    lsmr_bad = [(r["seed"], c["grid_index"], c["step2"]["lsmr_istop"]) for r in records for c in r["cells"]
                if c["step2"]["lsmr_istop"] not in LSMR_OK]
    baseline = []
    for curve, idx, reading, allowed in BASELINE_LEVELS:
        got = per_point[idx][curve]["mean"]
        baseline.append({"curve": curve, "grid_index": idx, "gamma": grid[idx], "reading": reading,
                         "allowed": allowed, "mean": got, "ok": abs(got - reading) <= allowed})
    graph_ok = all(r["n"] == 32223 and r["edges"] == 443506 for r in records)
    return {
        "seeds": seeds, "grid": grid, "per_point": per_point,
        "ordering_violations": order_violations,
        "primary": {"margin": MARGIN, "max_cell_gap": max_cell, "min_cell_gap": float(min(c["gap"] for c in cells)),
                    "per_seed_max_gap": seed_max.tolist(), "mean_per_seed_max_gap": mean_gap,
                    "ci95_half_width": half, "decision": decision},
        "mechanism": {"ratios": ratios, "seeds_with_tenfold_drop": int(sum(x <= 0.1 for x in ratios)),
                      "seeds": k},
        "max_realized_l1_error": float(max(c["realized_l1_error"] for c in cells)),
        "max_equilibrium_residual": float(max(max(c["realized_residual"], c["perturbed_residual"]) for c in cells)),
        "lsmr_not_converged": lsmr_bad,
        "baseline_tolerance": {"graph_ok": graph_ok, "ordering_ok": not order_violations, "levels": baseline,
                               "all_ok": graph_ok and not order_violations and all(b["ok"] for b in baseline)},
        "seconds_per_seed": [r["seconds"] for r in records],
    }


def main(run_name):
    files = sorted(glob.glob(os.path.join(PKG, "results", run_name, "seed-*.json")))
    if not files:
        raise SystemExit(f"no seed files in results/{run_name}")
    records = [json.load(open(f)) for f in files]
    summary = summarize(records)
    summary["inputs"] = {os.path.relpath(f, PKG): integrity.sha256_file(f) for f in files}
    with integrity.open_new(os.path.join(PKG, "results", f"{run_name}-summary.json")) as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print(json.dumps({"primary": summary["primary"], "mechanism": summary["mechanism"],
                      "baseline_all_ok": summary["baseline_tolerance"]["all_ok"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
