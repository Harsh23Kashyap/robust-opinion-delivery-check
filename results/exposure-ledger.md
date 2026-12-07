# Exposure ledger

What I saw before the seal, in order. The evaluation draws (seeds 42 onward) were never computed before the seal.

1. Reading stage, 2026-12-02: the paper's Figure 1 (a) to (d) as rendered PNGs, my plot readings, and Tables 1 and 2. I read the authors' RQ1 script privately, but not its outputs: the repository ships none.
2. Probe 1 (through `prt heavy`, 600 s timeout): printed nothing. Nothing seen.
3. Probe 2, seed 0: graph size (32,223 nodes, 443,506 edges), the stationary distribution (39,739 iterations, smallest entry 2.6e-9), and a SuperLU solve that did not finish within about 75 s.
4. Probe 3, seed 0, at gamma 36.5 and 1,330 (near grid points 4 and 6, not on them):
   - Robust worst case 0.952181 (equalization over 1,498 nodes) and 0.725528 (8,839 nodes).
   - The realized worst case matched to 6 decimals, with L1 influence errors of 2.3e-7 and 2.0e-6.
   - LSMR took 2,432 and 2,554 iterations; eta was 62,441 and 30,048; the smallest support stubbornness was 4.2e-6 and 1.2e-6.
   - I saw these values before writing the Tolerance section of BASELINE_FIDELITY.md. The tolerance numbers come from the plot readings in item 1, not from this probe.
5. Development run, seeds 0 to 2, all 8 grid points: every field written by scripts/seed_worker.py (results/dev/) and the summary in results/dev-summary.json, used for the Verdict and the discriminating-power check (results/power-check.json).
6. Discriminating-power check: results/power-check.json, computed from the development summary only. It chose 6 draws (seeds 42 to 47) before the seal.
7. Not seen before the seal: any value from seeds 42 to 51, under my draw order or the paper's.
