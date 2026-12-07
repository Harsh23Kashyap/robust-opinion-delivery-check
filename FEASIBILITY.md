# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 managed by uv.
- Locked in environment/uv.lock (sha256 5f53733ffb9499d970accc44afa8c7348a669c34739f8d3a24f8672984c8436f): numpy 2.3.3, scipy 1.16.2, pytest 8.4.2, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0. The project file is environment/pyproject.toml (sha256 5972556481128cf51d6a8c48a30defcc0e710baaa1a75f35ae5f9154fb220984).
- Not used: Gurobi (commercial), and cvxpy, Clarabel and pymetis, which only panels (b) to (d) need.

## Install commands used

```
cd environment
UV_PYTHON=3.13 uv lock
UV_PYTHON=3.13 uv sync --frozen
```

## Pinned input

- SNAP soc-Epinions1, https://snap.stanford.edu/data/soc-Epinions1.txt.gz, downloaded 2026-12-02 into the shared cache (cache/datasets/snap-soc-epinions1/soc-Epinions1.txt.gz), 1,630,437 bytes, sha256 69a2dab71fa5e3a0715487599fc16ca17ddc847379325a6c765bbad6e3e36938. The copy in the authors' public repository has the same sha256. SNAP serves no versioned URL, so the sha256 is the pin.

## Preflight results

All from development probes on seed 0, outside the evaluation cohort:

- Graph: the largest strongly connected component has 32,223 nodes and 443,506 edges, matching Table 1. The build takes 0.24 s.
- Stationary distribution: the lazy power iteration took 39,739 iterations and 15 to 17 s. Its L1 residual is 2.8e-15 and its smallest entry is 2.6e-9.
- FJ equilibrium: a direct SuperLU solve (scipy spsolve) did not finish within about 75 s, so I dropped it. BiCGSTAB solves the a_init system in 0.02 s (relative residual 7.8e-13) and the Step 2 systems in 0.11 to 0.12 s. Those Step 2 solves have true relative residuals of 2.1e-8 and 1.9e-10, though BiCGSTAB reported convergence at 1e-12 on its own recursive residual. The worker records the true residual of every solve.
- Step 2: LSMR at atol = btol = 1e-6 took 2.2 to 2.4 s and 2,432 to 2,554 iterations per target.
- Unit tests: `environment/.venv/bin/python -m pytest -q tests/test_rom.py` gave 49 passed in 6.77 s. These include the closed form against the HiGHS LP on 36 small instances and the Step 2 realization on a small strongly connected graph.
- One earlier probe, launched through `prt heavy` with a 600 s timeout, printed nothing and left no record. The heavy queue had all four slots taken when I checked a minute later, so I treat that probe as never run.

## Cost estimate for the sealed run

Per draw: about 17 s for the stationary distribution, about 2.6 s for each of the 8 grid points (LSMR plus two equilibrium solves), and one LSMR solve at 1e-10 for the mechanism check, whose time has not been measured. That is about 1 minute per draw, plus time waiting in the shared heavy queue. The development run gives the measured value; see results/dev-summary.json.
