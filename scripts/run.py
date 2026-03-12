# ============================================================
#  run.py — Main Script
#  Option Pricing via Markov Chain Lattice
#
#  Run from project root:
#      python -m scripts.run
# ============================================================

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.config       import S0, K, r, sigma, T, N, OPTION_TYPE, CONVERGENCE_STEPS
from src.lattice      import build_lattice
from src.pricer       import price_european, price_american
from src.blackscholes import black_scholes
from src.visualize    import (plot_convergence,
                               plot_early_exercise_boundary,
                               plot_price_surface)

def section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def main():
    section("Parameters")
    print(f"  Stock:       S0={S0}, sigma={sigma:.0%}, r={r:.0%}")
    print(f"  Option:      {OPTION_TYPE.upper()}  K={K}  T={T}y")
    print(f"  Lattice:     N={N} steps")

    # ----------------------------------------------------------
    # 1. Price at N steps
    # ----------------------------------------------------------
    section(f"Pricing with N={N} Steps")

    lattice  = build_lattice(S0, sigma, r, T, N)
    eu       = price_european(lattice, K, OPTION_TYPE, r, T)
    am       = price_american(lattice, K, OPTION_TYPE, r, T)
    bs_price = black_scholes(S0, K, r, sigma, T, OPTION_TYPE)

    print(f"\n  European  (Lattice):      ${eu['price']:.4f}")
    print(f"  American  (Lattice):      ${am['price']:.4f}")
    print(f"  European  (Black-Scholes):${bs_price:.4f}")
    print(f"\n  Early Exercise Premium:   ${am['price'] - eu['price']:.4f}")
    print(f"  Lattice vs B-S Error:     ${abs(eu['price'] - bs_price):.6f}")

    # ----------------------------------------------------------
    # 2. Convergence analysis
    # ----------------------------------------------------------
    section("Convergence Analysis")
    print(f"  Sweeping N = {CONVERGENCE_STEPS} ...")

    eu_prices, am_prices = [], []
    for n in CONVERGENCE_STEPS:
        lat = build_lattice(S0, sigma, r, T, n)
        eu_prices.append(price_european(lat, K, OPTION_TYPE, r, T)["price"])
        am_prices.append(price_american(lat, K, OPTION_TYPE, r, T)["price"])
        print(f"    N={n:>4}  EU=${eu_prices[-1]:.4f}  AM=${am_prices[-1]:.4f}")

    print("\n  Generating plots ...")
    plot_convergence(CONVERGENCE_STEPS, eu_prices, am_prices,
                     bs_price, OPTION_TYPE)

    # ----------------------------------------------------------
    # 3. Early exercise boundary
    # ----------------------------------------------------------
    section("Early Exercise Boundary")
    boundary = am["exercise_boundary"]
    if boundary:
        print(f"  Boundary has {len(boundary)} nodes.")
        print(f"  At t=0 the critical price is ~${boundary[-1][1]:.2f}")
        print(f"  (Exercise put immediately if stock falls below this)")
    plot_early_exercise_boundary(boundary, T, K, OPTION_TYPE)

    # ----------------------------------------------------------
    # 4. Price surface (spot x volatility)
    # ----------------------------------------------------------
    section("Price Surface (Spot × Volatility)")
    print("  Building surface over S0∈[60,140], σ∈[10%,50%] ...")
    plot_price_surface(S0, K, r, T, OPTION_TYPE,
                       price_european, build_lattice, N=100)

    # ----------------------------------------------------------
    # Summary
    # ----------------------------------------------------------
    section("Summary")
    print(f"""
  The binomial lattice models stock price evolution as a
  discrete Markov chain with risk-neutral transition probabilities.

  Key results ({OPTION_TYPE.upper()} option, S0={S0}, K={K}, σ={sigma:.0%}, r={r:.0%}, T={T}y):

    European price  (N={N}):   ${eu['price']:.4f}
    American price  (N={N}):   ${am['price']:.4f}
    Black-Scholes (exact):    ${bs_price:.4f}
    Early exercise premium:   ${am['price'] - eu['price']:.4f}
    Lattice convergence error:${abs(eu['price'] - bs_price):.6f}

  As N → ∞, the lattice price converges to Black-Scholes,
  confirming the discrete Markov chain is a valid discretization
  of geometric Brownian motion.
    """)


if __name__ == "__main__":
    main()
