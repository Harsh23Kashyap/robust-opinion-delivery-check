# Baseline fidelity: RQ1, Figure 1 (a), Epinions

Reported, Ours and Tolerance were written on 2026-12-02 before the development-slice baseline ran. The Verdict was added after it ran.

## Reported

Theologis, Pitoura, Terzi and Tsaparas, Robust Opinion Maximization, arXiv 2610.41418v1, Section 6.1 (RQ1) and Figure 1 (a): polyhedral noise, no intervention budget, worst-case public opinion against the noise budget gamma on the largest strongly connected component of SNAP soc-Epinions1, mean and one standard deviation over 10 random draws. The authors release no outputs, logs or checkpoints (the results folder of the public repository is empty), so this baseline reruns the method on a development slice instead of replaying released outputs.

The values below are my readings of the plot, not numbers printed in the paper:

- Robust: 1.00 at gamma 0; 0.99 falling to 0.95 by gamma about 40; about 0.88 at gamma about 230; about 0.73 at gamma about 1,300; about 0.70 at the largest gamma (about 8,000).
- Nominal: about 0.52 at every gamma at or above rho_i*, with a band of about 0.39 to 0.65.
- Initial: falls from 0.50 to about 0.28.
- Robust-N (the robust target scored without noise): near 1.0, a dip to about 0.86 at gamma about 1,300, and back to about 1.0 at the largest gamma.
- The text states that Robust dominates Nominal and Initial at every noise level.
- Table 1: the component has 32,223 nodes and 443,506 edges.

## Ours

- Code: a fresh numpy and scipy implementation written from the paper (src/rom.py). The upstream code has no license and is not used or copied.
- Step 1: the Lemma 2 closed form (full reliance or equalization over the top-k inner opinions) in place of the Gurobi LP. Lemma 2 says the two give the same optimum; tests/test_rom.py checks this against the scipy HiGHS LP on small random instances.
- Adversary: the fractional knapsack over contributions q_i s_i with caps rho_i and total budget gamma.
- Graph: W rebuilt from soc-Epinions1.txt.gz (SNAP, sha256 69a2dab71fa5e3a0715487599fc16ca17ddc847379325a6c765bbad6e3e36938): largest strongly connected component, 0/1 adjacency, row-normalized.
- Initial: q_init from a_init by solving the FJ equilibrium with BiCGSTAB (relative tolerance 1e-12), because a direct SuperLU solve did not finish within 75 s on this graph.
- Draws: s and a_init from U(0, 1), rho from U(0.3, 0.7), with numpy default_rng in my own draw order, so no seed matches the paper's draws.
- Development slice: seeds 0, 1 and 2 (3 draws, against the paper's 10). The paper's seeds 42 to 51 are kept for the evaluation cohort.
- Grid: 0, 0.5 and 6 geometric points from 1 to n/4 = 8,055.75. The paper takes rho_i* and sum(rho)/2 from seed-42 draws; I use their expected values (0.5 and n/4) so that no evaluation draw is touched before the seal.
- Not run: panels (b) to (d), which need cvxpy, Clarabel and pymetis.

## Tolerance

Stated before the run. The baseline is within tolerance only if every line holds:

1. Graph: exactly 32,223 nodes and 443,506 edges.
2. Ordering: in each of the 3 development seeds and at each of the 8 grid points, Robust is at least Nominal and at least Initial (minus 1e-9 for rounding). Lemma 2 makes Robust the max-min optimum, so a violation means an implementation error.
3. Robust levels, mean over the 3 seeds: within 0.05 of 1.00 at gamma 0, of 0.95 at gamma 36.5, of 0.88 at gamma 220.6, of 0.73 at gamma 1,332 and of 0.70 at gamma 8,055.75.
4. Nominal level: mean within 0.10 of 0.52 at each grid point from gamma 1 up. The band is wider because Nominal depends on a single rho draw per seed.
5. Initial levels: mean within 0.05 of 0.50 at gamma 0 and of 0.28 at gamma 8,055.75.
6. Robust-N levels: mean within 0.05 of 0.86 at gamma 1,332 and of 1.0 at gamma 8,055.75.

## Verdict

Within tolerance on all 6 lines. Label: actual local execution, development slice only (seeds 0 to 2), run on 2026-12-02 through `prt heavy` with one gzip receipt per seed in results/dev/receipts/. Each draw took 33.5 to 34.9 s. The numbers come from results/dev-summary.json.

- One correction to the text above: the grid point written as 1,332 is 1,333.17 (rom.gamma_grid). The rule applies to that grid point; no number in the rule changed.
- Graph: 32,223 nodes and 443,506 edges.
- Ordering: no violations in 24 cells (3 seeds by 8 grid points).
- Robust, mean over 3 seeds, against the plot reading: 1.0000 against 1.00 at gamma 0, 0.9521 against 0.95 at 36.51, 0.8850 against 0.88 at 220.63, 0.7262 against 0.73 at 1,333.17, and 0.6955 against 0.70 at 8,055.75. The largest distance is 0.0050.
- Nominal: 0.5848 (sd 0.0967) at every grid point from gamma 1 up, against the 0.52 reading. The distance of 0.065 is inside the 0.10 allowance. With 3 draws, Nominal rests on 3 single values of rho at argmax s. The knapsack gives Nominal s*(1 - rho*), which is Lemma 2's form, not the text's rho* s*.
- Initial: 0.4984 at gamma 0 and 0.2768 at 8,055.75, against 0.50 and 0.28.
- Robust-N: 0.8556 at 1,333.17 and 0.9955 at 8,055.75, against 0.86 and 1.0. At 8,055.75 all 3 draws switch to full reliance (support 1), which matches the paper's rebound of Robust-N at the largest gamma.
- Discrepancy decision: none needed.
