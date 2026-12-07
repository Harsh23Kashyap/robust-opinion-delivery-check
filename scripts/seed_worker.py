"""Score one random draw on the gamma grid: Robust, Robust-N, Nominal, Initial and the realized Step 2 influence."""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402
from src import rom  # noqa: E402

EDGES = os.environ.get("ROM_EDGES") or os.path.abspath(
    os.path.join(PKG, "..", "..", "cache", "datasets", "snap-soc-epinions1", "soc-Epinions1.txt.gz"))
STEP2_TOL = 1e-6
MECHANISM_TOL = 1e-10
PERTURBATION = 0.01


def score_seed(seed, edges=EDGES):
    started = time.time()
    src, dst = rom.load_edges(edges)
    walk, m = rom.largest_scc_walk(src, dst)
    n = walk.shape[0]
    pi, pi_iters = rom.stationary(walk)
    pi_residual = float(np.abs(walk.T @ pi - pi).sum())
    s, a_init, rho = rom.draw(seed, n)
    q_init, init_residual = rom.fj_influence(walk, a_init)
    q_nom = rom.nominal_target(s)
    cells = []
    for idx, gamma in enumerate(rom.gamma_grid(n)):
        q_star, value, case, k = rom.robust_target(s, rho, gamma)
        a_star, info = rom.step2_stubbornness(walk, pi, q_star, atol=STEP2_TOL, btol=STEP2_TOL)
        q_real, real_residual = rom.fj_influence(walk, a_star)
        rng = np.random.default_rng([seed, 7, idx])
        a_pert = np.clip(a_star * (1.0 + PERTURBATION * rng.uniform(-1.0, 1.0, n)), 0.0, 1.0)
        q_pert, pert_residual = rom.fj_influence(walk, a_pert)
        target_wc = rom.worst_case(q_star, s, rho, gamma)
        realized_wc = rom.worst_case(q_real, s, rho, gamma)
        cells.append({
            "grid_index": idx, "gamma": gamma, "case": case, "support": k,
            "robust_closed_form": value, "robust": target_wc, "robust_n": float(q_star @ s),
            "nominal": rom.worst_case(q_nom, s, rho, gamma), "initial": rom.worst_case(q_init, s, rho, gamma),
            "realized": realized_wc, "gap": target_wc - realized_wc,
            "realized_l1_error": float(np.abs(q_real - q_star).sum()), "realized_residual": real_residual,
            "perturbed": rom.worst_case(q_pert, s, rho, gamma), "perturbed_residual": pert_residual,
            "step2": info,
        })
    worst = max(cells, key=lambda c: c["realized_l1_error"])
    q_star, _, _, _ = rom.robust_target(s, rho, worst["gamma"])
    a_tight, info_tight = rom.step2_stubbornness(walk, pi, q_star, atol=MECHANISM_TOL, btol=MECHANISM_TOL)
    q_tight, tight_residual = rom.fj_influence(walk, a_tight)
    mechanism = {
        "grid_index": worst["grid_index"], "tolerance": MECHANISM_TOL,
        "l1_error_at_step2_tol": worst["realized_l1_error"],
        "l1_error_at_tight_tol": float(np.abs(q_tight - q_star).sum()),
        "realized_residual": tight_residual, "step2": info_tight,
    }
    return {
        "seed": seed, "n": n, "edges": m, "pi_iterations": pi_iters, "pi_residual_l1": pi_residual,
        "initial_residual": init_residual, "step2_tol": STEP2_TOL, "perturbation": PERTURBATION,
        "cells": cells, "mechanism": mechanism, "seconds": round(time.time() - started, 3),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    record = score_seed(a.seed)
    with integrity.open_new(a.out) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"seed": a.seed, "seconds": record["seconds"], "max_gap": max(c["gap"] for c in record["cells"])}))


if __name__ == "__main__":
    main()
