# validate

`validate_extension.py` checks the sealed run from its outputs only: the seed files, receipts, progress log, summaries and PROTOCOL.md. It never imports src/ or scripts/. It recomputes the primary endpoint, the per-draw maxima, the decision and every count, then plants 13 corruptions and confirms each is rejected. It writes results/extension-validation.json and refuses to overwrite an existing record.

Run from the package folder: `environment/.venv/bin/python validate/validate_extension.py`.
