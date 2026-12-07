"""Polyhedral path of Robust Opinion Maximization (arXiv 2610.41418v1), written fresh from the paper.

FJ model: z = (I - (I - A) W)^-1 A s with W row-stochastic. Influence q = A y where
(I - W^T (I - A)) y = (1/n) 1, so public opinion is q^T s and q lies on the simplex.
"""
import gzip

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import bicgstab, lsmr


def load_edges(path):
    src, dst = [], []
    with gzip.open(path, "rt") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            u, v = line.split()
            src.append(int(u))
            dst.append(int(v))
    return np.asarray(src, dtype=np.int64), np.asarray(dst, dtype=np.int64)


def largest_scc_walk(src, dst):
    """Row-normalized 0/1 adjacency of the largest strongly connected component (edge u -> v: u listens to v)."""
    ids, inv = np.unique(np.concatenate([src, dst]), return_inverse=True)
    m = len(src)
    adj = sp.csr_matrix((np.ones(m), (inv[:m], inv[m:])), shape=(len(ids), len(ids)))
    adj.data[:] = 1.0
    _, labels = connected_components(adj, directed=True, connection="strong")
    keep = np.flatnonzero(labels == np.bincount(labels).argmax())
    sub = adj[keep][:, keep].tocsr()
    sub.data[:] = 1.0
    out_deg = np.asarray(sub.sum(axis=1)).ravel()
    walk = sp.diags(1.0 / out_deg) @ sub
    return walk.tocsr(), int(sub.nnz)


def stationary(walk, tol=1e-15, max_iter=200000):
    """pi with pi^T W = pi^T, by power iteration on the lazy walk (I + W) / 2."""
    n = walk.shape[0]
    wt = walk.T.tocsr()
    pi = np.full(n, 1.0 / n)
    for it in range(max_iter):
        nxt = 0.5 * (pi + wt @ pi)
        nxt /= nxt.sum()
        if np.abs(nxt - pi).sum() < tol:
            return nxt, it + 1
        pi = nxt
    raise RuntimeError("stationary distribution did not converge")


def fj_influence(walk, a, rtol=1e-12, maxiter=50000):
    """Solve (I - W^T (I - A)) y = (1/n) 1 by BiCGSTAB; SuperLU fill-in on this graph is too slow."""
    n = walk.shape[0]
    system = (sp.identity(n, format="csr") - walk.T @ sp.diags(1.0 - a)).tocsr()
    rhs = np.full(n, 1.0 / n)
    y, info = bicgstab(system, rhs, x0=rhs.copy(), rtol=rtol, atol=0.0, maxiter=maxiter)
    if info != 0:
        raise RuntimeError(f"BiCGSTAB did not converge (info {info})")
    rel_residual = float(np.linalg.norm(system @ y - rhs) / np.linalg.norm(rhs))
    return a * y, rel_residual


def draw(seed, n):
    rng = np.random.default_rng(seed)
    s = rng.uniform(0.0, 1.0, n)
    a_init = rng.uniform(0.0, 1.0, n)
    rho = rng.uniform(0.3, 0.7, n)
    return s, a_init, rho


def gamma_grid(n):
    """{0, E[rho]} plus 6 geometric points from 1 to E[sum rho] / 2 = n / 4."""
    return [0.0, 0.5] + [float(g) for g in np.geomspace(1.0, n / 4.0, 6)]


def worst_case(q, s, rho, gamma):
    """Adversary for 0 <= delta <= rho, sum delta <= gamma: a fractional knapsack on contributions q_i s_i."""
    c = q * s
    order = np.argsort(-c, kind="stable")
    caps = rho[order]
    spent = np.minimum(caps, np.maximum(gamma - (np.cumsum(caps) - caps), 0.0))
    return float(c.sum() - (c[order] * spent).sum())


def robust_target(s, rho, gamma):
    """Lemma 2: the better of full reliance on argmax s(1 - rho) and equalization over the top-k inner opinions."""
    n = len(s)
    reliance = s * (1.0 - rho)
    best_l = int(np.argmax(reliance))
    order = np.argsort(-s, kind="stable")
    inv_cum = np.cumsum(1.0 / s[order])
    k = np.arange(1, n + 1)
    eq_val = np.where(k > np.floor(gamma), (k - gamma) / inv_cum, -np.inf)
    best_k = int(np.argmax(eq_val)) + 1
    q = np.zeros(n)
    if reliance[best_l] >= eq_val[best_k - 1]:
        q[best_l] = 1.0
        return q, float(reliance[best_l]), "full reliance", 1
    top = order[:best_k]
    q[top] = (1.0 / s[top]) / inv_cum[best_k - 1]
    return q, float(eq_val[best_k - 1]), "equalization", best_k


def nominal_target(s):
    q = np.zeros(len(s))
    q[int(np.argmax(s))] = 1.0
    return q


def step2_stubbornness(walk, pi, q_star, atol=1e-6, btol=1e-6, maxiter=None):
    """Theorem 1: a_i = q_i / (y0_i + eta pi_i), with (I - W^T) y0 = (1/n) 1 - W^T q solved by LSMR."""
    n = walk.shape[0]
    wt = walk.T.tocsr()
    system = (sp.identity(n, format="csr") - wt).tocsr()
    rhs = np.full(n, 1.0 / n) - wt @ q_star
    sol = lsmr(system, rhs, atol=atol, btol=btol, maxiter=maxiter)
    y0, istop, itn = sol[0], int(sol[1]), int(sol[2])
    support = q_star > 0
    eta = float(np.max((q_star[support] - y0[support]) / pi[support]))
    a = np.zeros(n)
    a[support] = q_star[support] / (y0[support] + eta * pi[support])
    residual = float(np.linalg.norm(system @ y0 - rhs))
    return a, {"lsmr_istop": istop, "lsmr_iterations": itn, "eta": eta, "lsmr_residual": residual,
               "a_min_support": float(a[support].min()), "a_max": float(a.max())}
