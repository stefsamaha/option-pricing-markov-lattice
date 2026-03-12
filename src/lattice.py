# ============================================================
#  lattice.py — Binomial Markov Chain Lattice
# ============================================================
#
#  THEORY:
#  We model the stock price as a discrete Markov chain.
#  At each time step dt, the stock either:
#    - goes UP   by factor u = exp(sigma * sqrt(dt))
#    - goes DOWN by factor d = 1/u
#
#  The risk-neutral probability of an UP move is:
#    p = (exp(r * dt) - d) / (u - d)
#
#  This p is NOT the real probability — it's the probability
#  that makes the expected return equal to the risk-free rate.
#  This is the foundation of no-arbitrage pricing.
#
#  The lattice is recombining: an up move followed by a down
#  move lands on the same node as down then up.
#  This means N steps produce N+1 terminal nodes, not 2^N.
# ============================================================

import numpy as np


def build_lattice(S0: float, sigma: float, r: float,
                  T: float, N: int) -> dict:
    """
    Build a recombining binomial lattice.

    Parameters
    ----------
    S0    : initial stock price
    sigma : annual volatility
    r     : annual risk-free rate
    T     : time to expiration (years)
    N     : number of time steps

    Returns
    -------
    dict with keys:
        dt   : length of each time step
        u    : up factor
        d    : down factor
        p    : risk-neutral up probability
        q    : risk-neutral down probability
        S    : (N+1) x (N+1) stock price lattice
               S[i, j] = price at step j after i up-moves
    """
    dt = T / N
    u  = np.exp(sigma * np.sqrt(dt))    # up factor
    d  = 1.0 / u                         # down factor (recombining)

    # Risk-neutral probability
    p  = (np.exp(r * dt) - d) / (u - d)
    q  = 1.0 - p

    # Sanity check: p must be in (0, 1) for no-arbitrage
    assert 0 < p < 1, (
        f"Risk-neutral probability p={p:.4f} out of (0,1). "
        "Check your parameters."
    )

    # Build stock price lattice
    # S[i, j] = S0 * u^i * d^(j-i)  at time step j with i up-moves
    S = np.zeros((N + 1, N + 1))
    for j in range(N + 1):          # time steps
        for i in range(j + 1):      # number of up-moves
            S[i, j] = S0 * (u ** i) * (d ** (j - i))

    return {"dt": dt, "u": u, "d": d, "p": p, "q": q, "S": S, "N": N}
