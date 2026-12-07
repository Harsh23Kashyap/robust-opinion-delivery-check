# src

`rom.py` holds the method, written fresh from the paper: the Lemma 2 closed form for the polyhedral Step 1 target, the knapsack adversary, a BiCGSTAB solve for the Friedkin-Johnsen equilibrium, and Theorem 1's Step 2 with LSMR. It is sealed in results/freeze.json, so any edit breaks the seal.

Tests: from the package folder, `environment/.venv/bin/python -m pytest -q tests/test_rom.py`.
