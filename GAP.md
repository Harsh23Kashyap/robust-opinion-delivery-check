# Gap: Robust Opinion Maximization (arXiv 2610.41418v1)

Written 2026-12-02 at quick depth, from pages 1 to 9 of the paper, the reading notes and a development probe on seed 0. Nothing here comes from the appendix (pages 10 to 16), which I did not read.

## Demonstrated

- Claim: under the Friedkin-Johnsen (FJ) model, choosing node stubbornness in two steps (Step 1 finds the target influence vector that maximizes the worst-case public opinion; Step 2 finds a stubbornness vector that produces that influence) beats the Nominal solution, which trusts the inner opinions, and the Initial stubbornness. The paper shows this as worst-case public opinion against the noise budget.
- Evidence for the claim I reproduce: RQ1, Figure 1 (a), on the largest strongly connected component of SNAP soc-Epinions1 (32,223 nodes, 443,506 edges, Table 1), mean and one standard deviation over 10 random draws. Lemma 2 gives Step 1 in closed form for polyhedral noise, and Theorem 1 proves that on a strongly connected graph every target influence vector can be produced by some stubbornness vector.
- Assumptions: W is row-stochastic (the body does not say how it is weighted; the public code row-normalizes the 0/1 adjacency). Inner opinions s and initial stubbornness come from U(0, 1), and the noise caps rho come from U(0.3, 0.7). Noise is multiplicative: s_hat = s (1 - delta), with 0 <= delta_i <= rho_i and sum delta_i <= gamma.
- Table 2 also reports runtimes (Step 1 by Algorithm 1 takes 0.0020 s on Epinions), which I do not reproduce.

## Reproducible here

- Panel (a), polyhedral noise without a budget, needs only numpy and scipy: the Lemma 2 closed form, the knapsack adversary and one sparse FJ solve for Initial. The graph rebuilt from the SNAP file matches Table 1 exactly (32,223 nodes and 443,506 edges, development probe).
- Step 2 (Theorem 1) runs in about 2.3 s per target on this laptop with scipy's LSMR at atol 1e-6, the setting in the public code. One FJ equilibrium solve by BiCGSTAB takes about 0.1 s (development probe on seed 0, 2 grid points).
- Not reproducible at quick depth: panels (b) to (d), which need cvxpy, Clarabel and pymetis, and any Gurobi run (Gurobi is not free software).

## Weakness

- RQ1 scores the Step 1 target q* directly, never the influence produced by the Step 2 stubbornness vector. In panel (a) the Robust, Robust-N and Nominal curves are functions of s, rho and gamma alone; the graph W enters only through Initial. Figure 1 (a) therefore does not test whether the robustness survives the intervention that would be applied to the network.
- Step 2 is numerically delicate on Epinions. The smallest stationary probability is 2.6e-9, eta reaches 30,048 to 62,441, and the stubbornness of support nodes goes down to about 1e-6 (development probe on seed 0, 2 grid points). Theorem 1 is exact, so any realization gap comes from the LSMR tolerance and the equilibrium solve. The paper does not report that gap.
- Smaller issues, recorded but not tested: the panel (b) script uses correlation 0.6 while the text says 0.4; the text's rho_i* s_i* for Nominal conflicts with Lemma 2's s (1 - rho); all node attributes except the graph are synthetic draws.

## Prior work

- The paper itself proves exact reachability (Theorem 1) and, in Section 5, adds a budget because unbudgeted interventions "may be extreme". In pages 1 to 9 it reports no numerical check of the realized influence. The appendix may contain one; I did not read it.
- Closest work met in the reading: Abebe, Chan, Kleinberg, Liang, Parkes, Sozio and Tsourakakis, Opinion Dynamics Optimization by Varying Susceptibility to Persuasion via Non-Convex Local Search, ACM TKDD 16(2), article 33 (https://doi.org/10.1145/3466617), which the paper cites for the stubbornness-adjustment variant. It optimizes stubbornness directly for the nominal problem, with no worst-case noise. I did not search for later work (quick depth).

## Outcomes

- Useful, equivalence: the realized worst-case public opinion equals the Step 1 target within 0.005 at every grid point of every evaluation draw. The RQ1 curves would then hold for the applied intervention, not only for the target.
- Useful, loss: a realization gap above 0.005. The reported robustness would then overstate what Step 2 delivers at the paper's solver settings.
- Inconclusive: neither rule in PROTOCOL.md is met.
- Failure: LSMR or BiCGSTAB does not converge, the baseline falls outside BASELINE_FIDELITY.md's tolerance, or the seal check fails. Any of these blocks a claim.
