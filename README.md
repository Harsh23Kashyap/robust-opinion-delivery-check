# Realization check for Robust Opinion Maximization

An independent study of Robust Opinion Maximization (Theologis, Pitoura, Terzi and Tsaparas, arXiv 2610.41418v1); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## What this is

The paper picks a target influence vector q* that maximizes the worst-case public opinion under noise in the opinions (Step 1). It then builds a stubbornness vector that realizes q* in the Friedkin-Johnsen model (Step 2, Theorem 1). Its RQ1 experiments score q* directly. This study reimplements the polyhedral path from the paper and measures what the Step 2 vector delivers once it is applied to the network. The anonymous public repository that describes itself as the paper's code has no license, so none of it is copied here.

## Question

On SNAP soc-Epinions1, in the Figure 1 (a) setting (polyhedral noise, no intervention budget), does the Step 2 vector, solved with LSMR at atol = btol = 1e-6, deliver the Step 1 worst-case public opinion to within 0.005?

## Finding

- Yes. The gap WC(q*) minus WC(q_real) stayed within 7.8e-7 in 48 of 48 cells (6 draws, seeds 42 to 47, by 8 noise budgets gamma from 0 to 8,055.75). 0 of 48 cells reached the 0.005 margin fixed before the run, so the decision under PROTOCOL.md is equivalence.
- Control: the Step 1 target q* itself, which no stubbornness vector can beat. On the same draws, the paper's baselines kept their order. Robust was at least Nominal and at least Initial in 48 of 48 cells, and at gamma 8,055.75 it beat the better of the two on 6 of 6 draws, by 0.037 to 0.336.
- Source of the gap: the largest L1 distance between realized and target influence was 4.4e-6. Rerunning Step 2 at atol = btol = 1e-10 cut it at least tenfold in 6 of 6 draws, so the error comes from the LSMR tolerance.
- Main limit: only panel (a), and 6 draws instead of the paper's 10, in a different draw order.

## What was reproduced, extended and built

- Reproduced: the Epinions graph, whose largest strongly connected component has 32,223 nodes and 443,506 edges, as in the paper's Table 1, and the panel (a) curves. Robust averaged 1.0000, 0.9526, 0.8852, 0.7265 and 0.6967 at gamma 0, 36.51, 220.63, 1,333.17 and 8,055.75, against my plot readings of 1.00, 0.95, 0.88, 0.73 and 0.70. All 15 level checks stated before the run were within tolerance (BASELINE_FIDELITY.md).
- Extended and measured: the Step 2 delivery check above, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Built: a static site in website/ with one application, a case inspector. You pick a draw and a budget, inspect the evidence, compare with the baselines, step through the budgets and download a case record. Its one chart, the gap ruler, plots the 48 gaps on a log scale against the 0.005 margin.

## How to run

You need uv, Python 3.13 and Node with npm. A CPU is enough.

1. Environment and data: follow environment/README.md (`uv sync --frozen`, then download soc-Epinions1.txt.gz and check its sha256).
2. Tests, from this folder: `environment/.venv/bin/python -m pytest -q tests/test_rom.py`. Here: 49 passed.
3. Runs: `environment/.venv/bin/python scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze.py extension`. Each script refuses to start if its output folder already exists, so the recorded results cannot be overwritten.
4. Validator: `validate/validate_extension.py` reads only the seed files, receipts, summaries and PROTOCOL.md, and never imports src/ or scripts/. It writes results/extension-validation.json and will not overwrite an existing record.
5. Rerun: results/rerun.json records the clean rerun in the same locked environment. 6 of 6 draws matched, with a largest absolute difference of 0.0 on every compared field. The rerun driver is not part of this release.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). Set `SITE_BASE` to the path the host serves the site under (default `./`).
7. A downloaded case record: `python3 website/tools/check_export.py <record.json>`.

## Evidence labels

- actual local execution: the sealed run, results/extension-summary.json.
- separately implemented local validation: results/extension-validation.json, 35 of 35 checks passed and 13 of 13 planted corruptions rejected.
- clean rerun: results/rerun.json.
- locally QA checked: qa/qa-report.json, 40 of 40 checks passed on the final run.
- awaiting deployment: the site has not been deployed.

## Limits

- 6 draws, not the paper's 10. The seeds are among the paper's 42 to 51, but the draw order differs, so these are not the paper's draws.
- Only panel (a): polyhedral noise with no budget, on one graph. Every node attribute (s, a_init and rho) is a synthetic draw.
- My Figure 1 readings are good to about 0.01 to 0.02, so the level checks test agreement with the plot, not with printed numbers.
- The validator recomputed every number from stored scalars and did not re-solve the FJ systems, because the seed files do not store the 32,223-entry vectors.
- The rerun used the same locked environment (Python 3.13.14, numpy 2.3.3, scipy 1.16.2), not a freshly built one.
- I read pages 1 to 9 of 16. The appendix may contain a realization check of its own.
- The result agrees with Theorem 1. It adds a measured size for the floating-point gap at the solver setting of the public code.

## Licenses and credits

- Code in this repository: MIT (LICENSE).
- Paper: arXiv 2610.41418v1, under the arXiv non-exclusive distribution license 1.0. It is cited, not redistributed.
- Data: SNAP soc-Epinions1. The SNAP page states no license and asks users to cite Richardson, Agrawal and Domingos, Trust Management for the Semantic Web, ISWC 2003. The file is not redistributed here. See DATA_AND_LICENSES.md.
- Dependencies and the design checklist: THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
