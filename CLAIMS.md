# Claims

Every sentence and number meant for the site or the email, with its evidence label and the records that back it. claims.json holds the same list with display_values.

## C1 (clean rerun)

The Step 2 stubbornness vector delivered the Step 1 worst-case public opinion to within 7.8e-7 in 48 of 48 cells (6 draws, seeds 42 to 47, by 8 noise budgets gamma from 0 to 8,055.75), against a margin of 0.005 fixed before the run.

Evidence: results/extension-summary.json#/primary/max_cell_gap; results/extension-validation.json#/recomputed/primary_endpoint; results/rerun.json#/recomputed/rerun/primary_endpoint; results/extension-summary.json#/grid; PROTOCOL.md

Display values: 2, 1, 7.8e-7, 48, 6, 42, 47, 8, 0, 8,055.75, 0.005

## C2 (separately implemented local validation)

0 of 48 cells reached the margin, so the decision under the protocol is equivalence.

Evidence: results/extension-validation.json#/recomputed/discordant_cells; results/extension-validation.json#/recomputed/decision

Display values: 0, 48

## C3 (separately implemented local validation)

The largest gap per draw ran from 1.0e-7 to 7.8e-7 over the 6 draws, with mean 3.5e-7 and a 95% t half-width of 2.6e-7 (5 degrees of freedom), far inside the 0.0005 precision floor.

Evidence: results/extension-validation.json#/recomputed/per_draw_max_gap; results/extension-validation.json#/recomputed/mean_per_draw_max_gap; results/extension-validation.json#/recomputed/ci95_half_width; PROTOCOL.md

Display values: 1.0e-7, 7.8e-7, 6, 3.5e-7, 95%, 2.6e-7, 5, 0.0005

## C4 (actual local execution)

The largest strongly connected component of SNAP soc-Epinions1 has 32,223 nodes and 443,506 edges, the same as the paper's Table 1.

Evidence: results/extension/seed-42.json#/n; results/extension/seed-42.json#/edges; BASELINE_FIDELITY.md

Display values: 1, 32,223, 443,506

## C5 (separately implemented local validation)

A separately implemented validator passed 35 of 35 checks and rejected 13 of 13 planted corruptions.

Evidence: results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests; results/extension-validation.json#/passed

Display values: 35, 13

## C6 (clean rerun)

A clean rerun matched on 6 of 6 draws, with a largest absolute difference of 0.0 on every compared field.

Evidence: results/rerun.json#/max_abs_differences; results/rerun.json#/matched; results/rerun.json#/worker_exit_codes

Display values: 6, 0.0

## C7 (separately implemented local validation)

Robust was at least Nominal and at least Initial in 48 of 48 cells, and at gamma 8,055.75 it beat the better of the two on 6 of 6 draws, by 0.037 to 0.336.

Evidence: results/extension-validation.json#/recomputed/ordering_violations; results/extension-validation.json#/recomputed/robust_beats_best_baseline_at_last_gamma; results/extension-validation.json#/recomputed/robust_minus_best_baseline_at_last_gamma_range

Display values: 48, 8,055.75, 6, 0.037, 0.336

## C8 (actual local execution)

Robust averaged 1.0000, 0.9526, 0.8852, 0.7265 and 0.6967 at gamma 0, 36.51, 220.63, 1,333.17 and 8,055.75, against my plot readings of 1.00, 0.95, 0.88, 0.73 and 0.70, and all 15 level checks stated before the run were within tolerance.

Evidence: results/extension-summary.json#/baseline_tolerance/levels; BASELINE_FIDELITY.md

Display values: 1.0000, 0.9526, 0.8852, 0.7265, 0.6967, 0, 36.51, 220.63, 1,333.17, 8,055.75, 1.00, 0.95, 0.88, 0.73, 0.70, 15

## C9 (separately implemented local validation)

The largest L1 distance between realized and target influence was 4.4e-6, and rerunning Step 2 at atol = btol = 1e-10 multiplied it by 3.7e-5 to 2.4e-4, a tenfold or larger drop in 6 of 6 draws, which places the error in the LSMR tolerance of 1e-6.

Evidence: results/extension-validation.json#/recomputed/max_realized_l1_error; results/extension-validation.json#/recomputed/mechanism_ratios; results/extension-validation.json#/recomputed/mechanism_tenfold_drops; results/extension-validation.json#/recomputed/mechanism_attribution

Display values: 1, 4.4e-6, 2, 1e-10, 3.7e-5, 2.4e-4, 6, 1e-6

## C10 (separately implemented local validation)

A 1% random perturbation of the stubbornness vector cost up to 9.2e-4 of worst-case public opinion (at gamma 1,333.17), more than 1,000 times the largest realization gap and below the 0.005 margin.

Evidence: results/extension-validation.json#/recomputed/max_implementation_noise_loss; results/extension-validation.json#/recomputed/max_implementation_noise_loss_gamma; results/extension-validation.json#/recomputed/primary_endpoint

Display values: 1%, 9.2e-4, 1,333.17, 1,000, 0.005

## C11 (separately implemented local validation)

6 of 6 workers exited 0, and LSMR stopped with code 1 in 48 of 48 cells, after 272 to 2,542 iterations.

Evidence: results/extension/progress.jsonl; results/extension-run.json#/exit_code; results/extension-validation.json#/recomputed/lsmr_stop_outside_allowed; results/extension-validation.json#/recomputed/lsmr_iterations_range; results/extension/seed-42.json#/cells; results/extension/seed-43.json#/cells; results/extension/seed-44.json#/cells; results/extension/seed-45.json#/cells; results/extension/seed-46.json#/cells; results/extension/seed-47.json#/cells

Display values: 6, 0, 1, 48, 272, 2,542

## C12 (separately implemented local validation)

8 of 48 gaps were negative, the smallest -2.9e-9, all at gamma 0 or 8,055.75, where the target puts all influence on 1 node.

Evidence: results/extension-validation.json#/recomputed/negative_gaps; results/extension-validation.json#/recomputed/min_cell_gap; results/extension-validation.json#/recomputed/negative_gap_locations

Display values: 8, 48, -2.9e-9, 0, 8,055.75, 1

## C13 (actual local execution)

The largest equilibrium residual was 5.0e-5, at seed 43 and gamma 0 (a 1-node support), and the other 47 cells were at most 4.6e-7.

Evidence: results/extension-validation.json#/recomputed/max_realized_residual; results/extension-validation.json#/recomputed/max_realized_residual_at; results/extension/seed-43.json#/cells/7/realized_residual

Display values: 5.0e-5, 43, 0, 1, 47, 4.6e-7

## C14 (actual local execution)

On this graph Step 2 needs eta from 3,097 to 6,245,394 over the 48 cells, and stubbornness as small as 6.2e-7 on the support (seed 47, gamma 1,333.17).

Evidence: results/extension/seed-42.json#/cells; results/extension/seed-43.json#/cells; results/extension/seed-44.json#/cells; results/extension/seed-45.json#/cells; results/extension/seed-46.json#/cells; results/extension/seed-47.json#/cells; results/extension/seed-47.json#/cells/6/step2/a_min_support

Display values: 2, 3,097, 6,245,394, 48, 6.2e-7, 47, 1,333.17

## C15 (locally frozen)

The run covers Figure 1 (a) only, with 6 draws instead of the paper's 10, in my own draw order, on one graph whose node attributes are synthetic draws.

Evidence: PROTOCOL.md; results/freeze.json

Display values: 1, 6, 10

## C16 (separately implemented local validation)

The result agrees with Theorem 1 and does not contradict the paper.

Evidence: results/extension-validation.json#/recomputed/decision; GAP.md

Display values: 1

## C17 (unrun)

Panels (b) to (d) of Figure 1, a rerun from a freshly built environment, re-solving the FJ systems in the validator and appendix pages 10 to 16 are unrun.

Evidence: PROTOCOL.md; results/rerun.json; results/extension-validation.json; READ_COVERAGE.json

Display values: 1, 10, 16
