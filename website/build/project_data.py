"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SEEDS = [42, 43, 44, 45, 46, 47]
CELL_FIELDS = ["grid_index", "gamma", "case", "support", "robust", "robust_closed_form", "realized", "gap", "robust_n",
               "nominal", "initial", "perturbed", "realized_l1_error", "realized_residual"]
STEP2_FIELDS = ["lsmr_istop", "lsmr_iterations", "eta", "a_min_support"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def project_cells():
    cells = []
    for seed in SEEDS:
        rec = load(f"results/extension/seed-{seed}.json")
        assert rec["seed"] == seed
        for c in rec["cells"]:
            cell = {"seed": seed, **{k: c[k] for k in CELL_FIELDS}, **{k: c["step2"][k] for k in STEP2_FIELDS}}
            cells.append(cell)
    return cells


def project_levels(summary):
    return [{k: lv[k] for k in ("grid_index", "gamma", "reading", "allowed", "mean", "ok")}
            for lv in summary["baseline_tolerance"]["levels"] if lv["curve"] == "robust"]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"
    summary = load("results/extension-summary.json")
    recomputed = load("results/extension-validation.json")["recomputed"]
    claims = load("claims.json")["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "seeds": summary["seeds"],
        "grid": summary["grid"],
        "margin": summary["primary"]["margin"],
        "primary_endpoint": recomputed["primary_endpoint"],
        "decision": recomputed["decision"],
        "max_implementation_noise_loss": recomputed["max_implementation_noise_loss"],
        "levels": project_levels(summary),
        "cells": project_cells(),
    }
    assert len(data["cells"]) == len(SEEDS) * len(data["grid"])
    assert max(c["gap"] for c in data["cells"]) == data["primary_endpoint"]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "with", len(data["cells"]), "cells")


if __name__ == "__main__":
    main()
