# Sources

All checked or downloaded on 2026-12-02.

## Chosen paper

- Nikos Theologis, Evaggelia Pitoura, Evimaria Terzi, Panayiotis Tsaparas. Robust Opinion Maximization. arXiv 2610.41418v1, 30 Oct 2026.
  - Abstract page: https://arxiv.org/abs/2610.41418
  - PDF: https://arxiv.org/pdf/2610.41418v1, 16 pages, sha256 2f29f0e1544b447d248c1d007ab6f11aed2f7e7aed68d7953ba45402021edd89
  - LaTeX source bundle: https://arxiv.org/e-print/2610.41418 (includes the plot PDFs behind Figure 1)
  - License: arXiv non-exclusive distribution license 1.0 (http://arxiv.org/licenses/nonexclusive-distrib/1.0/)
  - Used for: the method, the RQ1 setup and results, Figures 1 to 3, Tables 1 and 2, and the stated limitations.

## Code

- https://github.com/SubmissionCode99/Robust-Opinion-Maximization, commit 696bef75e5dce52d29afc2db9750908647b24e32 (7 May 2026), shallow clone.
  - License: none (no LICENSE file in the repository).
  - Used for: reading the RQ1 code path (src/rq1.py, src/core.py, src/graph_loader.py) as a private reference only. None of it is copied into public files.
- https://anonymous.4open.science/r/Robust-Opinion-Maximization-26D3, the code link in the paper's footnote.
  - Status: its file API returned `{"error": "repository_expired"}`.
  - Used for: recording that the link printed in the paper no longer serves code.

## Data

- SNAP soc-Epinions1: https://snap.stanford.edu/data/soc-Epinions1.html, file soc-Epinions1.txt.gz.
  - License: none stated on the page. Requested citation: M. Richardson, R. Agrawal, P. Domingos, Trust Management for the Semantic Web, ISWC 2003.
  - Used for: checking the paper's graph statistics (largest strongly connected component of 32,223 nodes and 443,506 edges). It is also the input graph for the reproduction.

## Screened, not chosen

- Karan Vombatkere, Evimaria Terzi. Approximate Pareto Frontiers for Submodular Utility and Cost Tradeoffs. arXiv 2602.15964v2, 9 Sep 2026, https://arxiv.org/abs/2602.15964, CC BY 4.0. Source bundle https://arxiv.org/e-print/2602.15964.
  - Used for: candidate screening only (the venue header, the hardware line and the experiments section).
- https://github.com/kvombatkere/Pareto-Teams, commit 20dea8c8313cd0bff40451cb88e33ce0127d2d6a (22 May 2026). License: none (no LICENSE file at the repository root under either common default branch name).
  - Used for: checking the data format during screening. I deleted the clone afterwards.

## Affiliation check

- Boston University, Department of Computer Science faculty profile: https://www.bu.edu/cs/profiles/evimaria-terzi/
  - Used for: confirming the professor's affiliation.
