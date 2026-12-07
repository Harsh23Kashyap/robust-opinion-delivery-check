# Environment setup on a fresh machine

Needs a CPU-only machine with uv installed (for example `brew install uv`). No GPU, Docker, solver license or network access is needed after the data download.

1. Create the environment from the lockfile:

   ```
   cd environment
   uv python install 3.13
   UV_PYTHON=3.13 uv sync --frozen
   ```

2. Download the graph and check its hash:

   ```
   curl -L -o soc-Epinions1.txt.gz https://snap.stanford.edu/data/soc-Epinions1.txt.gz
   shasum -a 256 soc-Epinions1.txt.gz
   # expect 69a2dab71fa5e3a0715487599fc16ca17ddc847379325a6c765bbad6e3e36938
   ```

   Put the file at `../../cache/datasets/snap-soc-epinions1/soc-Epinions1.txt.gz` relative to the package root, or set `ROM_EDGES=/absolute/path/soc-Epinions1.txt.gz`.

3. Run the tests from the package root:

   ```
   environment/.venv/bin/python -m pytest -q tests/test_rom.py
   ```

4. Runs, from the package root. Each refuses to start if its output folder already exists:

   ```
   environment/.venv/bin/python scripts/run_dev.py        # development slice, seeds 0 to 2
   environment/.venv/bin/python scripts/analyze.py dev
   environment/.venv/bin/python scripts/run_extension.py  # sealed evaluation cohort; checks results/freeze.json first
   environment/.venv/bin/python scripts/analyze.py extension
   ```

The scripts import the toolkit's `prt.integrity` module from `../../toolkit`. On a machine without the toolkit, copy `prt/integrity.py` to that path.
