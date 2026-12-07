"""Discriminating-power check on the development summary: the smallest cohort that resolves the endpoint and the ordering."""
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

MARGIN = 0.005
PRECISION_FLOOR = MARGIN / 10
SD_INFLATION = 10.0
MAX_COHORT = 10


def main():
    dev = json.load(open(os.path.join(PKG, "results", "dev-summary.json")))
    records = [json.load(open(os.path.join(PKG, rel))) for rel in sorted(dev["inputs"])]
    seed_max = np.array(dev["primary"]["per_seed_max_gap"])
    sd_plan = max(SD_INFLATION * float(seed_max.std(ddof=1)), 1e-6)
    rows = []
    for n in range(2, MAX_COHORT + 1):
        half = float(stats.t.ppf(0.975, n - 1) * sd_plan / np.sqrt(n))
        rows.append({"n": n, "ci95_half_width": half, "clears_floor": half <= PRECISION_FLOOR,
                     "sign_test_p_all_positive": 2 * 0.5 ** n})
    n_precision = min(r["n"] for r in rows if r["clears_floor"])
    n_sign = min(r["n"] for r in rows if r["sign_test_p_all_positive"] < 0.05)
    diffs = np.array([[c["robust"] - max(c["nominal"], c["initial"]) for c in r["cells"][2:]] for r in records])
    worst_point = int(np.argmin(diffs.mean(axis=0)))
    d = diffs[:, worst_point]
    n_order = None
    for n in range(2, MAX_COHORT + 1):
        if d.mean() - stats.t.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n) > 0:
            n_order = n
            break
    chosen = max(n_precision, n_sign, n_order or MAX_COHORT)
    out = {
        "dev_seeds": dev["seeds"], "dev_per_seed_max_gap": seed_max.tolist(), "sd_inflation": SD_INFLATION,
        "planning_sd": sd_plan, "margin": MARGIN, "precision_floor": PRECISION_FLOOR, "rows": rows,
        "n_precision": n_precision, "n_sign_test": n_sign,
        "ordering_check": {"grid_index": worst_point + 2, "dev_differences": d.tolist(), "n_needed": n_order},
        "chosen_cohort_size": min(chosen, MAX_COHORT),
        "evaluation_seeds": list(range(42, 42 + min(chosen, MAX_COHORT))),
    }
    with integrity.open_new(os.path.join(PKG, "results", "power-check.json")) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("planning_sd", "n_precision", "n_sign_test", "ordering_check",
                                          "chosen_cohort_size", "evaluation_seeds")}, indent=1))


if __name__ == "__main__":
    main()
