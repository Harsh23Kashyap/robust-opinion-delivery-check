"""Run seed_worker.py once per seed with a gzip receipt each; refuses to reuse a run directory."""
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402

WORKER = os.path.join(PKG, "scripts", "seed_worker.py")


def preflight(pkg, run_dir, require_seal):
    problems = []
    if require_seal:
        if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
            problems.append("no seal at results/freeze.json")
        else:
            problems += integrity.check_seal(pkg)
    if os.path.exists(run_dir):
        problems.append(f"run directory already exists: {run_dir}")
    return problems


def run(pkg, run_name, seeds, require_seal, timeout=1200):
    run_dir = os.path.join(pkg, "results", run_name)
    problems = preflight(pkg, run_dir, require_seal)
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    os.makedirs(os.path.join(run_dir, "receipts"))
    progress = os.path.join(run_dir, "progress.jsonl")
    for seed in seeds:
        out = os.path.join(run_dir, f"seed-{seed:02d}.json")
        env = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0"}
        if os.environ.get("ROM_EDGES"):
            env["ROM_EDGES"] = os.environ["ROM_EDGES"]
        receipt = integrity.run_with_receipt(
            [sys.executable, WORKER, "--seed", str(seed), "--out", out],
            os.path.join(run_dir, "receipts", f"seed-{seed:02d}.json.gz"),
            cwd=pkg, timeout=timeout, env=env)
        integrity.append_progress(progress, {"seed": seed, "returncode": receipt["returncode"],
                                             "timed_out": receipt["timed_out"], "seconds": receipt["seconds"],
                                             "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        print(json.dumps({"seed": seed, "returncode": receipt["returncode"], "seconds": receipt["seconds"]}), flush=True)
        if receipt["returncode"] != 0:
            raise SystemExit(f"seed {seed} failed; see its receipt")
