# Protocol: does the Step 2 intervention deliver the RQ1 worst-case public opinion?

## Status at registration

UNRUN; locally frozen. Registered on 2026-12-02, before any evaluation draw (seed 42 onward) was computed. The development slice (seeds 0 to 2) and the probes listed in results/exposure-ledger.md were seen before the seal.

## Question

RQ1 of Robust Opinion Maximization (arXiv 2610.41418v1, Figure 1 (a)) scores the Step 1 target influence q* directly. Does the stubbornness vector built by Step 2 (Theorem 1, with LSMR at atol = btol = 1e-6 as in the public code) deliver the same worst-case public opinion on the Epinions graph, under polyhedral noise and with no budget?

## Hypothesis

Theorem 1 makes the Step 2 construction exact on a strongly connected graph, so any gap comes from floating-point error in the LSMR solve and the equilibrium solve. That error is far below what a 0.005 change in worst-case public opinion needs. Prediction: on every evaluation draw and at every one of the 8 grid points, the realized worst-case public opinion is within 0.005 of the Step 1 target.

## Data

- Graph: SNAP soc-Epinions1 (https://snap.stanford.edu/data/soc-Epinions1.txt.gz, sha256 69a2dab71fa5e3a0715487599fc16ca17ddc847379325a6c765bbad6e3e36938). I take the largest strongly connected component and row-normalize its 0/1 adjacency, giving 32,223 nodes and 443,506 edges.
- Synthetic draws per seed, from numpy default_rng(seed) in this order: s from U(0, 1), a_init from U(0, 1) and rho from U(0.3, 0.7), each of length 32,223.
- Grid: gamma in {0, 0.5, 1, 6.0426, 36.5126, 220.6295, 1,333.1677, 8,055.75}, from rom.gamma_grid(32223).

## Evaluation cohort

- Rule, fixed now: draws with seeds 42 to 47 (6 draws), each scored at all 8 grid points, for 48 cells. results/power-check.json sets the size by the rule in the Analysis plan. All 6 seeds are among the paper's seeds 42 to 51, but my draw order differs, so they are not the paper's draws.
- Development slice, used before the seal: seeds 0, 1 and 2 at all 8 grid points. These seeds are not part of the cohort.

## Methods

- Step 1: the Lemma 2 closed form (src/rom.py, robust_target). tests/test_rom.py checks it against the HiGHS LP on 36 small instances.
- Step 2: Theorem 1 (step2_stubbornness).
  - y0 comes from LSMR at atol = btol = 1e-6 on (I - W^T) y0 = (1/n) 1 - W^T q*.
  - pi comes from power iteration on the lazy walk.
  - eta = max over the support of (q*_i - y0_i) / pi_i.
  - a_i = q*_i / (y0_i + eta pi_i) on the support, and 0 elsewhere.
- Realized influence: q_real = a y, where (I - W^T (I - A)) y = (1/n) 1 is solved by BiCGSTAB at rtol 1e-12. The true residual is recorded.
- Scoring: worst-case public opinion WC(q) under the fractional knapsack adversary (caps rho_i, total gamma), applied to q* and to q_real at the same gamma.
- Mechanism check: at each draw's grid point with the largest L1 error ||q_real - q*||_1, rerun Step 2 at atol = btol = 1e-10 and record the new L1 error.
- Code: scripts/run_extension.py runs scripts/seed_worker.py once per seed, with one gzip receipt per seed. scripts/analyze.py extension writes results/extension-summary.json.

## Control

The control is the Step 1 target q* itself. It is the max-min optimum over the whole simplex, so no stubbornness vector can score higher, and the gap measures exactly what realization loses. The paper's Nominal (all influence on argmax s) and Initial (a_init) curves are scored on the same draws as the baseline ordering.

## Primary endpoint

g(seed, gamma) = WC(q*) - WC(q_real). The primary endpoint is the largest g over the 48 cells. Numerical target: below 0.005.

## Analysis plan

- Independent unit: the draw (seed). Each of the 6 draws gives 8 cells, and the cells of one draw share s, a_init and rho. The per-draw summary is the largest gap over its 8 grid points.
- Equivalence margin for a tie: 0.005 in worst-case public opinion, below the 0.01 to 0.02 precision of my readings of Figure 1.
- Decision rules:
  - Equivalence: every one of the 48 cells has g < 0.005.
  - Loss: the mean of the 6 per-draw maxima, minus the 95% t half-width with 5 degrees of freedom, is above 0.005.
  - Inconclusive: anything else.
- Discordant-pair floor: a cell is discordant when g >= 0.005. Equivalence needs zero discordant cells; one discordant cell blocks it.
- Minimum detectable effect and sample size, from results/power-check.json:
  - Planning sd: 10 times the standard deviation of the per-draw maximum gap on the 3 development draws, with a floor of 1e-6.
  - The cohort is the smallest that clears all three conditions, capped at the paper's 10:
    - the 95% half-width of the mean per-draw maximum is at most 0.0005, a tenth of the margin;
    - an exact two-sided sign test with every draw favoring Robust over Nominal and Initial gives p < 0.05, which needs at least 6 draws (p = 0.03125);
    - the t lower bound of Robust minus the better of Nominal and Initial, at the closest development grid point from gamma 1 up, is above 0.
- Discriminating-power check (results/power-check.json, development slice):
  - The 3 per-draw maximum gaps were 3.1e-7, 1.5e-6 and 5.9e-7, so the planning sd is 6.3e-6. At 6 draws the 95% half-width would be 6.6e-6, far inside the 0.0005 floor; precision alone needs 2 draws.
  - The tightest ordering point is gamma 8,055.75, where Robust minus the better of Nominal and Initial was 0.216, 0.087 and 0.029 on the 3 development draws; its t lower bound clears 0 from 6 draws.
  - The sign test also needs 6, so the cohort is 6 draws. The design can show the paper's ordering and resolve the 0.005 margin at that size.
- Seeds: draws use seeds 42 to 47. The perturbation draw for each cell uses default_rng([seed, 7, grid index]).
- Method: deterministic computation per cell. The t interval is used only for the loss rule. Baseline ordering violations (Robust below Nominal or Initial by more than 1e-9) are counted and reported; any violation means an implementation error and blocks every claim.

## Secondary measures

- Per cell: the L1 error ||q_real - q*||_1, the LSMR stop code and iteration count, eta, the smallest support stubbornness, and the equilibrium residuals.
- Implementation-noise loss: WC(q*) - WC(q_pert), where a_pert = clip(a* (1 + 0.01 u), 0, 1) and u comes from U(-1, 1).
- Mechanism check: the number of draws whose L1 error drops at least tenfold at atol = btol = 1e-10. If it drops in at least 5 of 6 draws, the error is attributed to the LSMR tolerance; otherwise it is attributed to the equilibrium solve.
- The baseline curves (Robust, Robust-N, Nominal and Initial), mean and sd per grid point.

## Costs

The development run took 33.5 to 34.9 s per draw (results/dev-summary.json), including the mechanism check. The sealed run is 6 draws in one `prt heavy` job: about 3.5 minutes of CPU, plus queue time, with a 1,200 s timeout per draw. It writes 6 seed files of about 6.5 KB each and 6 gzip receipts.

## Rerun tolerance

A clean rerun (fresh environment from environment/uv.lock, same input sha256) must match:

- the case and support of every cell exactly;
- robust, robust_closed_form, robust_n, nominal and initial within 1e-12;
- realized, gap and perturbed within 1e-9;
- the decision string exactly.

Timings are excluded.

## Failure handling

- If a draw's worker exits nonzero or times out, the runner stops. The receipt and progress lines stay, and nothing is retried into the same folder. A fix needs AMENDMENT-1.md and a new run folder.
- An LSMR stop code outside {0, 1, 2, 4, 5} in any cell is reported with the cell. Equivalence then needs zero such cells.
- If BiCGSTAB fails to converge, the worker raises, and the draw fails as above.
- If results/freeze.json is missing or any sealed file changed, the runner refuses to start.

## Validation scope

A separate validator, written by a different agent from the raw seed JSON files and this protocol, recomputes:

- every gap as robust minus realized;
- the per-draw maxima, the decision and the ordering counts;
- the agreement of robust with robust_closed_form within 1e-9.

It does not re-solve the FJ systems, because the seed files store scalars, not the 32,223-entry vectors.

## Unrun

- The sealed extension on seeds 42 to 47: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze.py extension`.
- The clean rerun and the separate validation.
- Panels (b) to (d) (cvxpy, Clarabel and pymetis), and any Gurobi comparison.
- Appendix pages 10 to 16 of the paper.
