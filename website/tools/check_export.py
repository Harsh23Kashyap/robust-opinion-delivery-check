"""Check a case record downloaded from the case inspector against the site's data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 only if the record names this data file, cites known claims, copies its cell exactly and its derived gap,
margin test and comparison deltas recompute from the copied values.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        fail("usage: check_export.py <export.json> [data.json]")
    record = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if not data_path:
        fail("no data.json found; build the site first")
    data = json.load(open(data_path))
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        fail("data.json does not match its own data_sha256")
    if record.get("schema") != 1:
        fail("schema is not 1")
    if record.get("package_version") != data["package_version"] or record.get("data_sha256") != data["data_sha256"]:
        fail("record was not made from this data.json")
    ids = {c["id"] for c in data["claims"]}
    if not record.get("claim_ids") or not set(record["claim_ids"]) <= ids:
        fail(f"claim ids {record.get('claim_ids')} are not all in data.json")
    case = record.get("case") or {}
    match = [c for c in data["cells"] if c["seed"] == case.get("seed") and c["grid_index"] == case.get("grid_index")]
    if len(match) != 1:
        fail("the case is not one of the saved cells")
    cell = match[0]
    if case != cell:
        diff = sorted(k for k in set(case) | set(cell) if case.get(k) != cell.get(k))
        fail(f"case fields differ from data.json: {diff}")
    derived = record.get("derived") or {}
    gap = cell["robust"] - cell["realized"]
    if abs(derived.get("gap_recomputed", float("nan")) - gap) > 1e-15 or abs(gap - cell["gap"]) > 1e-12:
        fail("derived gap does not recompute as robust minus realized")
    if derived.get("margin") != data["margin"] or derived.get("within_margin") is not (gap < data["margin"]):
        fail("margin test does not recompute")
    for name in ("realized", "perturbed", "robust_n", "nominal", "initial"):
        want = cell[name] - cell["robust"]
        got = (derived.get("minus_robust") or {}).get(name)
        if got is None or abs(got - want) > 1e-15:
            fail(f"comparison delta for {name} does not recompute")
    print(f"PASS case record: seed {cell['seed']}, budget index {cell['grid_index']}, gap {gap:.3e}, "
          f"within margin {gap < data['margin']}, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main()
