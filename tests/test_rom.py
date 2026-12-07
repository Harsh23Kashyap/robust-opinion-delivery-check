import json
import os
import sys

import numpy as np
import pytest
from scipy.optimize import linprog

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402
from src import rom  # noqa: E402
import runner  # noqa: E402


def lp_robust(s, rho, gamma):
    """max_q min_delta q^T (s (1 - delta)) through the knapsack dual: variables q (n), t, u (n)."""
    n = len(s)
    cost = np.concatenate([-s, [gamma], rho])
    a_ub = np.hstack([np.diag(s), -np.ones((n, 1)), -np.eye(n)])
    a_eq = np.concatenate([np.ones(n), [0.0], np.zeros(n)])[None, :]
    res = linprog(cost, A_ub=a_ub, b_ub=np.zeros(n), A_eq=a_eq, b_eq=[1.0], bounds=[(0, None)] * (2 * n + 1),
                  method="highs")
    assert res.status == 0
    return -res.fun


def lp_inner(q, s, rho, gamma):
    c = q * s
    res = linprog(-c, A_ub=np.ones((1, len(s))), b_ub=[gamma], bounds=list(zip(np.zeros(len(s)), rho)), method="highs")
    assert res.status == 0
    return c.sum() + res.fun


def small_graph(n, seed):
    rng = np.random.default_rng(seed)
    src = list(range(n)) + list(rng.integers(0, n, 3 * n))
    dst = [(i + 1) % n for i in range(n)] + list(rng.integers(0, n, 3 * n))
    keep = [(u, v) for u, v in zip(src, dst) if u != v]
    return rom.largest_scc_walk(np.array([u for u, _ in keep]), np.array([v for _, v in keep]))[0]


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("gamma", [0.0, 0.5, 1.0, 2.7, 5.0, 9.5])
def test_closed_form_equals_lp_optimum(seed, gamma):
    s, _, rho = rom.draw(seed, 14)
    q, value, _, _ = rom.robust_target(s, rho, gamma)
    assert value == pytest.approx(lp_robust(s, rho, gamma), abs=1e-9)
    assert rom.worst_case(q, s, rho, gamma) == pytest.approx(value, abs=1e-9)
    assert q.sum() == pytest.approx(1.0) and q.min() >= 0


@pytest.mark.parametrize("seed", range(5))
def test_knapsack_adversary_equals_lp(seed):
    rng = np.random.default_rng(100 + seed)
    s, _, rho = rom.draw(seed, 20)
    q = rng.dirichlet(np.ones(20))
    for gamma in (0.0, 0.3, 2.0, 7.5, 30.0):
        assert rom.worst_case(q, s, rho, gamma) == pytest.approx(lp_inner(q, s, rho, gamma), abs=1e-10)


def test_scc_walk_is_row_stochastic_and_keeps_largest_component():
    src = np.array([0, 1, 2, 3, 4, 5, 5])
    dst = np.array([1, 2, 0, 4, 3, 0, 3])
    walk, m = rom.largest_scc_walk(src, dst)
    assert walk.shape == (3, 3) and m == 3
    assert np.allclose(np.asarray(walk.sum(axis=1)).ravel(), 1.0)


def test_fj_influence_matches_dense_formula():
    walk = small_graph(30, 1)
    n = walk.shape[0]
    a = np.random.default_rng(2).uniform(0.05, 1.0, n)
    dense = np.linalg.inv(np.eye(n) - np.diag(1 - a) @ walk.toarray()) @ np.diag(a)
    q, residual = rom.fj_influence(walk, a)
    assert np.allclose(q, dense.sum(axis=0) / n, atol=1e-12)
    assert residual < 1e-10


@pytest.mark.parametrize("gamma", [0.0, 1.5, 6.0, 12.0])
def test_step2_realizes_the_target(gamma):
    walk = small_graph(40, 3)
    n = walk.shape[0]
    pi, _ = rom.stationary(walk)
    s, _, rho = rom.draw(5, n)
    q_star, _, _, _ = rom.robust_target(s, rho, gamma)
    a, info = rom.step2_stubbornness(walk, pi, q_star, atol=1e-12, btol=1e-12)
    assert a.min() >= 0 and a.max() <= 1 + 1e-12
    q_real, _ = rom.fj_influence(walk, a)
    assert np.abs(q_real - q_star).sum() < 1e-8


def test_preflight_refuses_missing_or_broken_seal_and_existing_run(tmp_path):
    pkg = str(tmp_path)
    run_dir = os.path.join(pkg, "results", "extension")
    assert any("no seal" in p for p in runner.preflight(pkg, run_dir, require_seal=True))
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    os.makedirs(os.path.join(pkg, "results"))
    integrity.seal(pkg, ["PROTOCOL.md"])
    assert runner.preflight(pkg, run_dir, require_seal=True) == []
    (tmp_path / "PROTOCOL.md").write_text("edited after the seal\n")
    assert any("changed" in p for p in runner.preflight(pkg, run_dir, require_seal=True))
    os.makedirs(run_dir)
    assert any("already exists" in p for p in runner.preflight(pkg, run_dir, require_seal=False))


def test_outputs_are_write_once(tmp_path):
    path = tmp_path / "results" / "seed-00.json"
    with integrity.open_new(str(path)) as f:
        json.dump({"seed": 0}, f)
    with pytest.raises(FileExistsError):
        integrity.open_new(str(path))
