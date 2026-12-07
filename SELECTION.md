# Paper selection: Evimaria Terzi, Boston University

Checked 2026-12-02. This was a speed-first selection: I looked at no more than two candidates and took the first one that passed the feasibility gate. The gate requires a CPU-only Apple laptop, free tools installable with pip, public data, a primary experiment that finishes with its clean rerun in under 30 minutes, and an effect that still shows at that scale.

## Candidate 1: Robust Opinion Maximization

- Venue and year: arXiv preprint 2610.41418v1, submitted 30 Oct 2026. The LaTeX source contains a KDD '27 conference macro with a placeholder DOI. That is not evidence of acceptance, so I do not claim one.
- Authors and affiliations (from the arXiv metadata and the source author block): Nikos Theologis (University of Ioannina; Archimedes/Athena Research Center), Evaggelia Pitoura (University of Ioannina; Archimedes/Athena Research Center), Evimaria Terzi (Boston University) and Panayiotis Tsaparas (University of Ioannina; Archimedes/Athena Research Center). Terzi is author 3 of 4.
- Open access: https://arxiv.org/abs/2610.41418, under the arXiv non-exclusive distribution license 1.0.
- Code: the paper's footnote links to https://anonymous.4open.science/r/Robust-Opinion-Maximization-26D3. On 2026-12-02 that link returned `{"error": "repository_expired"}`. A public GitHub repository with the same name, https://github.com/SubmissionCode99/Robust-Opinion-Maximization (commit 696bef75e5dce52d29afc2db9750908647b24e32, 7 May 2026), has Python scripts for RQ1 to RQ3, and its README calls it the anonymized code for this paper. The account is anonymous, so the link to the authors rests on the matching name, README and experiment layout. It is not verified. The repository has no LICENSE file, so it stays a private reference and any public code will be a separate implementation written from the paper.
- Data: SNAP soc-Epinions1, https://snap.stanford.edu/data/soc-Epinions1.html. It has 75,879 nodes and 508,837 edges. Its largest strongly connected component has 32,223 nodes and 443,506 edges, which matches the paper's Table 1 exactly. The SNAP page states no license and asks users to cite Richardson, Agrawal and Domingos (ISWC 2003).
- Feasibility gate:
  - Authorship: pass.
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: pass as a private reference. The code is Python with pip packages (numpy, scipy, pandas, matplotlib, cvxpy, clarabel, pymetis). It has no license.
  - Data: pass. The SNAP edge list is public.
  - Compute fit: pass. The paper ran every experiment on a 16 GB Apple M4 MacBook Air. Its Table 2 reports 0.0020 s for the closed-form polyhedral Step 1 on Epinions and 6.57 s for the whole budgeted problem at b = 1. The code tries Gurobi first and falls back to the free Clarabel solver; the closed-form path needs neither. My estimate, not yet measured: the RQ1 sweep on Epinions over 10 seeds takes minutes, comfortably under 15 minutes per run.
  - Scale: pass. RQ1 is reported on Epinions itself, so the effect is tested at the paper's own scale.
- Substance scores (my assessment): scientific value 22 of 30; centrality 20 of 25 (opinion dynamics is in her area, but she is author 3 of 4); headroom 16 of 20; scale invariance 13 of 15; application and fit 8 of 10. Total 79 of 100.
  - Headroom: RQ1 scores the Step 1 target influence directly, not the influence produced by the Step 2 stubbornness vector. Inner opinions and noise bounds are synthetic uniform draws. The RQ1 script sets the echo-chamber noise correlation to 0.6, while the paper text says 0.4.

## Candidate 2: Approximate Pareto Frontiers for Submodular Utility and Cost Tradeoffs

- Venue and year: CIKM '26 according to the arXiv source header (DOI 10.1145/3799682.3841064, which I did not resolve). arXiv 2602.15964v2 is dated 9 Sep 2026; v1 is dated 17 Feb 2026.
- Authors and affiliations: Karan Vombatkere (Boston University) and Evimaria Terzi (Boston University). Terzi is author 2 of 2.
- Open access: https://arxiv.org/abs/2602.15964, under CC BY 4.0.
- Code: https://github.com/kvombatkere/Pareto-Teams (commit 20dea8c8313cd0bff40451cb88e33ce0127d2d6a, 22 May 2026), in Python. There is no LICENSE, LICENSE.md or LICENSE.txt at the repository root: raw.githubusercontent.com returned HTTP 404 for all three under both common default branch names.
- Data: team formation (Freelancer, Bibsonomy, IMDB), Yelp, NetPHY and NetHEPT. The repository ships these only as pickled .pkl and .dill files. The raw inputs that the preprocessing notebooks read, such as bibs_experts_1.txt and raw_data/yelp.csv, are not in the repository.
- Feasibility gate: authorship pass; access pass; artifact pass for private use only, because there is no license; data fail, because this project does not load pickles and the raw files are missing. I did not assess compute further; the paper reports a 16 GB Apple M1 MacBook Pro. Not chosen.
- Substance scores (my assessment): scientific value 21 of 30, centrality 22 of 25, headroom 14 of 20, scale invariance 12 of 15, application and fit 3 of 10. Total 72 of 100.

## Chosen paper

Chosen paper: Robust Opinion Maximization (arXiv 2610.41418v1). It was the first candidate I checked, and it passed every gate item. The code is pip-installable Python, the SNAP graph is public and matches the paper's Table 1, and the paper ran RQ1 on Epinions on a 16 GB Apple laptop. The reproduction target is RQ1 on Epinions (Figure 1): the worst-case public opinion of the Robust solution against the Nominal and Initial baselines, first as the noise budget grows (panels a and b), then as the intervention budget grows (panels c and d). The RQ2 runtime table is a wall-clock timing study, so it is not a reproduction target.
