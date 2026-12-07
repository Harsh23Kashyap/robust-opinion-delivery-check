# Substance

## What an expert learns

On Epinions, the Step 2 stubbornness vector of Theorem 1, solved with LSMR at the public code's 1e-6 tolerance, delivers the RQ1 worst-case public opinion to within 7.8e-7 of the Step 1 target in 48 of 48 cells, so the Figure 1 (a) curves hold for the applied intervention and not only for the target.

## Strongest objection

Theorem 1 already proves that Step 2 is exact on a strongly connected graph, so a small floating-point gap was the expected outcome, and the check adds a measured size rather than a new property. The cases where delivery could break were not tested: panels (b) to (d) (cvxpy, Clarabel and pymetis), budgets, other graphs, and the paper's own 10 draws (this run used 6 draws in my own draw order). On this graph Step 2 also needs eta up to 6,245,394 and stubbornness as small as 6.2e-7 on the support, and a 1% random error in applying the stubbornness cost up to 9.2e-4, more than 1,000 times the solver gap. Whether such a vector could be applied in practice is a separate question this run does not answer.

## Auditor verdict

Accept (2026-12-02). 17 of 17 claims trace to their records, and a recount from the 6 seed files (48 cells) matched every number checked. On its own the primary result is close to what Theorem 1 guarantees, so it would be thin. What keeps the package above the line is what the paper's RQ1 does not report: RQ1 scores the Step 1 targets, and this run shows that the applied Step 2 vector reaches them at the public code's tolerance, while needing eta from 3,097 to 6,245,394 and losing up to 9.2e-4 to a 1% application error. The objection above still stands. The email puts the 1% sensitivity to the author as its one question.
