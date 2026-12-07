# Findings

Paper: Robust Opinion Maximization (Theologis, Pitoura, Terzi and Tsaparas, arXiv 2610.41418v1), RQ1, Figure 1 (a): polyhedral noise, no intervention budget, SNAP soc-Epinions1. Every number below comes from runs on this laptop on 2 December 2026, except the ones marked as my readings of the paper's plot.

## Primary result

RQ1 scores the Step 1 target influence q* directly. I asked whether the stubbornness vector that Step 2 builds from q* (Theorem 1, LSMR at atol = btol = 1e-6, the setting in the public code) delivers the same worst-case public opinion once it is applied to the network.

- Yes, to within 7.8e-7 in 48 of 48 cells (6 draws, seeds 42 to 47, by 8 noise budgets gamma from 0 to 8,055.75). The margin fixed before the run was 0.005, and 0 of 48 cells reached it. The decision under PROTOCOL.md is equivalence.
- Largest gap per draw: 1.0e-7 to 7.8e-7 over the 6 draws, mean 3.5e-7, 95% t half-width 2.6e-7 (5 degrees of freedom). That half-width is far inside the 0.0005 precision floor set in the protocol, so the result is not inconclusive.
- Graph: the largest strongly connected component of soc-Epinions1 has 32,223 nodes and 443,506 edges, the same as the paper's Table 1.
- Evidence: actual local execution of the sealed protocol (results/extension-summary.json). A separately implemented local validation passed 35 of 35 checks and rejected 13 of 13 planted corruptions (results/extension-validation.json). A clean rerun matched on 6 of 6 draws, with a largest absolute difference of 0.0 on every compared field (results/rerun.json).

## Control

- The control is the Step 1 target q* itself. It is the max-min optimum over the simplex, so no stubbornness vector can score higher, and the gap WC(q*) minus WC(q_real) measures what realization loses.
- The paper's baselines, scored on the same 6 draws: Robust was at least Nominal and at least Initial in 48 of 48 cells (0 ordering violations). At the largest budget, gamma 8,055.75, Robust beat the better of Nominal and Initial on 6 of 6 draws, by 0.037 to 0.336.
- Levels against my readings of Figure 1 (a): Robust averaged 1.0000, 0.9526, 0.8852, 0.7265 and 0.6967 at gamma 0, 36.51, 220.63, 1,333.17 and 8,055.75, against readings of 1.00, 0.95, 0.88, 0.73 and 0.70. All 15 level checks stated before the run (Robust, Nominal, Initial and Robust-N) were within tolerance.

## Where the gap comes from

- The largest L1 distance between q_real and q* was 4.4e-6 over the 48 cells.
- Mechanism check: at each draw's grid point with the largest L1 distance, rerunning Step 2 at atol = btol = 1e-10 multiplied that distance by 3.7e-5 to 2.4e-4, a drop of at least tenfold in 6 of 6 draws. Under the protocol rule (at least 5 of 6), the error comes from the LSMR tolerance and not from the equilibrium solve.
- For scale: a 1% random perturbation of the stubbornness vector cost up to 9.2e-4 of worst-case public opinion (at gamma 1,333.17). That is more than 1,000 times the largest realization gap, and still below the 0.005 margin.

## What failed or looked odd

- No run failed. 6 of 6 workers exited 0, and LSMR stopped with code 1 in 48 of 48 cells, after 272 to 2,542 iterations.
- 8 of 48 gaps were negative, the smallest -2.9e-9. All 8 sit at gamma 0 or gamma 8,055.75, where the target puts all influence on 1 node. I read them as rounding.
- The largest equilibrium residual was 5.0e-5, at seed 43 and gamma 0 (a 1-node support). The other 47 cells were at most 4.6e-7. The protocol set no residual threshold, so this is reported and not counted as a failure.
- Step 2 needs extreme values on this graph: eta ran from 3,097 to 6,245,394 over the 48 cells, and the smallest stubbornness on the support was 6.2e-7 (seed 47, gamma 1,333.17).

## Limits

- 6 draws, not the paper's 10. The seeds are among the paper's 42 to 51, but my draw order differs, so these are not the paper's draws.
- Only panel (a): polyhedral noise with no budget, on one graph. Every node attribute (s, a_init and rho) is a synthetic draw.
- Two grid points depend on the data in the paper (rho_i* and sum(rho)/2, taken from the seed-42 draw). I used their expected values, 0.5 and n/4 = 8,055.75.
- My Figure 1 readings are good to about 0.01 to 0.02, so the level checks test agreement with the plot, not with printed numbers.
- Nominal is scored as s*(1 minus rho*), the form in Lemma 2, while the paper's text gives rho* s*. Nominal averaged 0.4847 from gamma 1 up, against a reading of 0.52 and inside the 0.10 allowance.
- The validator recomputed every number from the stored scalars but did not re-solve the FJ systems, because the seed files do not store the 32,223-entry vectors.
- The rerun used the same locked environment (Python 3.13.14, numpy 2.3.3, scipy 1.16.2), not a freshly built one.
- I read pages 1 to 9 of 16. The appendix (pages 10 to 16) may contain a realization check of its own.
- The result agrees with Theorem 1 and does not contradict the paper. It adds a measured size for the floating-point gap at the solver setting of the public code.

## Unrun

- Panels (b) to (d) of Figure 1, which need cvxpy, Clarabel and pymetis, and any Gurobi comparison (Gurobi is not free software).
- A rerun from a freshly built environment: inside environment/, `UV_PROJECT_ENVIRONMENT="$PWD/.venv-fresh" uv sync --frozen`, then a copy of rerun/clean_rerun.py pointed at .venv-fresh and a new run directory.
- Re-solving the FJ systems inside the validator.
- Appendix pages 10 to 16.
