# ============================================================
#  blackscholes.py — Closed-Form Black-Scholes Benchmark
# ============================================================
#
#  THEORY:
#  Black-Scholes assumes stock price follows geometric Brownian
#  motion in continuous time. As N → ∞, the binomial lattice
#  converges to this continuous-time limit.
#
#  European Call:  C = S0*N(d1) - K*e^(-rT)*N(d2)
#  European Put:   P = K*e^(-rT)*N(-d2) - S0*N(-d1)
#
#  where:
#    d1 = [ln(S0/K) + (r + sigma²/2)*T] / (sigma*sqrt(T))
#    d2 = d1 - sigma*sqrt(T)
#    N(.) = cumulative standard normal distribution
#
#  We use this as ground truth to measure lattice convergence.
# ============================================================

import numpy as np
from scipy.stats import norm


def black_scholes(S0: float, K: float, r: float,
                  sigma: float, T: float,
                  option_type: str) -> float:
    """
    Compute exact Black-Scholes price for a European option.

    Parameters
    ----------
    S0          : current stock price
    K           : strike price
    r           : annual risk-free rate
    sigma       : annual volatility
    T           : time to expiration (years)
    option_type : 'call' or 'put'

    Returns
    -------
    float : option price
    """
    d1 = (np.log(S0 / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    if option_type == "call":
        price = S0 * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    elif option_type == "put":
        price = K * np.exp(-r * T) * norm.cdf(-d2) - S0 * norm.cdf(-d1)
    else:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")

    return price
