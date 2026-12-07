# scripts

- `run_dev.py`: development slice, seeds 0 to 2, into results/dev/.
- `run_extension.py`: the sealed cohort, seeds 42 to 47, into results/extension/. It checks results/freeze.json first.
- `runner.py` and `seed_worker.py`: one worker process per seed, with a receipt per worker.
- `analyze.py dev` or `analyze.py extension`: the summary JSON for a run.
- `power_check.py`: the draw count used in PROTOCOL.md.

Run from the package folder with `environment/.venv/bin/python scripts/<name>.py`. Each run script refuses to start if its output folder already exists. All of them are sealed in results/freeze.json.
