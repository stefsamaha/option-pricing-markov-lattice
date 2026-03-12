# ============================================================
#  pricer.py — European & American Option Pricing
# ============================================================
#
#  THEORY:
#
#  EUROPEAN option:
#    Can only be exercised AT expiration.
#    Pricing = backward induction through the lattice:
#      At terminal nodes: payoff = max(S-K, 0) for call
#                                  max(K-S, 0) for put
#      At earlier nodes:  V[i,j] = e^(-r*dt) * (p*V[i+1,j+1]
#                                              + q*V[i,  j+1])
#    This is just the discounted expected payoff under
#    the risk-neutral measure — a martingale pricing formula.
#
#  AMERICAN option:
#    Can be exercised AT ANY TIME up to expiration.
#    At each node we take the MAX of:
#      (a) continuation value  — keep holding (same as European)
#      (b) intrinsic value     — exercise now
#    This is dynamic programming on the Markov chain.
#    American puts are worth MORE than European puts because
#    early exercise can be optimal (you forgo time value but
#    gain immediate cash). Calls on non-dividend stocks are
#    never optimally exercised early.
# ============================================================

import numpy as np


def _terminal_payoff(S_terminal: np.ndarray,
                     K: float,
                     option_type: str) -> np.ndarray:
    """Compute payoffs at expiration."""
    if option_type == "call":
        return np.maximum(S_terminal - K, 0.0)
    elif option_type == "put":
        return np.maximum(K - S_terminal, 0.0)
    else:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")


def price_european(lattice: dict, K: float,
                   option_type: str, r: float, T: float) -> dict:
    """
    Price a European option by backward induction.

    Returns
    -------
    dict with:
        price       : fair value of the option today
        value_tree  : full (N+1)x(N+1) value lattice
    """
    N  = lattice["N"]
    S  = lattice["S"]
    p  = lattice["p"]
    q  = lattice["q"]
    dt = lattice["dt"]

    V = np.zeros((N + 1, N + 1))

    # Terminal payoffs
    for i in range(N + 1):
        V[i, N] = _terminal_payoff(S[i, N], K, option_type)

    # Backward induction
    discount = np.exp(-r * dt)
    for j in range(N - 1, -1, -1):
        for i in range(j + 1):
            V[i, j] = discount * (p * V[i + 1, j + 1] +
                                   q * V[i,     j + 1])

    return {"price": V[0, 0], "value_tree": V}


def price_american(lattice: dict, K: float,
                   option_type: str, r: float, T: float) -> dict:
    """
    Price an American option by backward induction with
    early exercise check at every node.

    Returns
    -------
    dict with:
        price            : fair value of the option today
        value_tree       : full value lattice
        exercise_boundary: list of (step, min_stock_price_at_which_exercise_is_optimal)
    """
    N  = lattice["N"]
    S  = lattice["S"]
    p  = lattice["p"]
    q  = lattice["q"]
    dt = lattice["dt"]

    V = np.zeros((N + 1, N + 1))

    # Terminal payoffs
    for i in range(N + 1):
        V[i, N] = _terminal_payoff(S[i, N], K, option_type)

    # Backward induction with early exercise
    discount = np.exp(-r * dt)
    exercise_boundary = []

    for j in range(N - 1, -1, -1):
        boundary_price = None
        for i in range(j + 1):
            continuation = discount * (p * V[i + 1, j + 1] +
                                        q * V[i,     j + 1])
            intrinsic    = _terminal_payoff(S[i, j], K, option_type)
            V[i, j]      = max(continuation, intrinsic)

            # Track early exercise boundary (for puts: lowest S where exercise optimal)
            if intrinsic > continuation and intrinsic > 0:
                if boundary_price is None or S[i, j] < boundary_price:
                    boundary_price = S[i, j]

        if boundary_price is not None:
            exercise_boundary.append((j * dt, boundary_price))

    return {
        "price": V[0, 0],
        "value_tree": V,
        "exercise_boundary": exercise_boundary
    }
