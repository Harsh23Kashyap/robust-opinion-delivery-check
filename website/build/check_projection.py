"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data body")
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if sorted(c["id"] for c in data["claims"]) != sorted(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = load("results/extension-summary.json")
    recomputed = load("results/extension-validation.json")["recomputed"]
    for key, want in (("seeds", summary["seeds"]), ("grid", summary["grid"]), ("margin", summary["primary"]["margin"]),
                      ("primary_endpoint", recomputed["primary_endpoint"]), ("decision", recomputed["decision"]),
                      ("max_implementation_noise_loss", recomputed["max_implementation_noise_loss"])):
        if data[key] != want:
            problems.append(f"{key} differs from results")
    levels = [lv for lv in summary["baseline_tolerance"]["levels"] if lv["curve"] == "robust"]
    if len(levels) != len(data["levels"]):
        problems.append("level count differs")
    for got, lv in zip(data["levels"], levels):
        if any(got[k] != lv[k] for k in got):
            problems.append(f"level at grid {lv['grid_index']} differs")
    by_key = {(c["seed"], c["grid_index"]): c for c in data["cells"]}
    seen = 0
    for seed in summary["seeds"]:
        for c in load(f"results/extension/seed-{seed}.json")["cells"]:
            got = by_key.get((seed, c["grid_index"]))
            if got is None:
                problems.append(f"cell {seed}/{c['grid_index']} missing")
                continue
            seen += 1
            for k, v in got.items():
                want = seed if k == "seed" else c["step2"][k] if k in c["step2"] else c[k]
                if v != want:
                    problems.append(f"cell {seed}/{c['grid_index']} field {k} differs")
    if seen != len(data["cells"]):
        problems.append("data.json has cells that are not in the seed files")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({seen} cells compared)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
