# Ideas

Quick depth, 2026-12-02. Four candidates; one is chosen.

## Candidates

1. Realized robustness of Step 2 (chosen). Solve the FJ equilibrium for the Step 2 stubbornness vector and score the influence it produces with the same knapsack adversary. Cost: one LSMR solve and one equilibrium solve per grid point, about 2.5 s each on Epinions.
2. Implementation noise in stubbornness. Perturb each a_i* by a factor drawn from U(0.99, 1.01), clip to [0, 1] and measure the loss in worst-case public opinion. Cost: one extra equilibrium solve per grid point. Kept as a secondary measure of candidate 1.
3. Average-case price of robustness. Score Robust and Nominal under random noise delta_i drawn from U(0, rho_i) instead of the adversary. This needs no graph, so it says nothing about the network.
4. Panel (b) with correlation 0.4 against 0.6, to settle which value produced the figure. It needs cvxpy, Clarabel and pymetis, so it does not fit quick depth.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Abebe, Chan, Kleinberg, Liang, Parkes, Sozio and Tsourakakis, Opinion Dynamics Optimization by Varying Susceptibility to Persuasion via Non-Convex Local Search, ACM TKDD 16(2), article 33 (https://doi.org/10.1145/3466617). It sets stubbornness for the nominal problem and has no adversarial noise or two-step target realization. The chosen paper's own Theorem 1 is the closest result: it proves the realization exact in exact arithmetic, and the check below measures it in floating point at the paper's solver settings.

## Chosen hypothesis

Mechanism: Theorem 1 makes the Step 2 construction exact on a strongly connected graph. Any gap between the target q* and the realized influence must therefore come from the floating-point solves: LSMR at atol = btol = 1e-6 for y0, and the equilibrium solve. On the development probe these errors moved the influence by 2.3e-7 to 2.0e-6 in L1 norm, more than three orders of magnitude below what a 0.005 change in public opinion needs.

Hypothesis: on the evaluation draws, the realized worst-case public opinion of the Step 2 intervention equals the Step 1 target within 0.005 at all 8 grid points.

Outcomes that can be told apart:

- Equivalence: every evaluation cell has a gap below 0.005.
- Loss: the mean over draws of each draw's largest gap is above 0.005, with its lower 95% bound above 0.005.
- Inconclusive: anything else.

Mechanism check: at each draw's grid point with the largest L1 realization error, rerun Step 2 at atol = btol = 1e-10. If the LSMR tolerance drives the error, it falls at least tenfold. If it does not fall, the error comes from the equilibrium solve, and I report it that way.
