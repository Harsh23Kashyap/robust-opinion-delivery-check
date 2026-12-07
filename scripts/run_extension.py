"""Sealed evaluation cohort: seeds 42 to 47 (size from results/power-check.json). Refuses to run without an intact seal."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from runner import PKG, run  # noqa: E402

SEEDS = list(range(42, 48))

if __name__ == "__main__":
    run(PKG, "extension", SEEDS, require_seal=True)
