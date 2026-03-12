# ============================================================
#  visualize.py — All Plots
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import os

OUTPUT_DIR = "data/outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

COLORS = {
    "european": "#2E86AB",
    "american": "#E84855",
    "bs":       "#3BB273",
    "boundary": "#F4A261",
    "grid":     "#E8E8E8",
}

def _style_ax(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.grid(True, color=COLORS["grid"], linewidth=0.8, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_convergence(steps: list, eu_prices: list,
                     am_prices: list, bs_price: float,
                     option_type: str):
    """
    Plot lattice price convergence toward Black-Scholes
    as the number of steps increases.
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(steps, eu_prices, "o-", color=COLORS["european"],
            linewidth=2, markersize=6, label="European (Lattice)")
    ax.plot(steps, am_prices, "s-", color=COLORS["american"],
            linewidth=2, markersize=6, label="American (Lattice)")
    ax.axhline(bs_price, color=COLORS["bs"], linewidth=2,
               linestyle="--", label=f"European Black-Scholes = ${bs_price:.4f}")

    _style_ax(ax,
              f"Lattice Convergence to Black-Scholes ({option_type.capitalize()} Option)",
              "Number of Lattice Steps (N)",
              "Option Price ($)")
    ax.legend(fontsize=10)
    ax.set_xscale("log")

    plt.tight_layout()
    path = f"{OUTPUT_DIR}/convergence_{option_type}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


def plot_early_exercise_boundary(boundary: list, T: float,
                                 K: float, option_type: str):
    """
    Plot the early exercise boundary for an American option.
    Shows the critical stock price below which early exercise
    is optimal (for puts).
    """
    if not boundary:
        print("  No early exercise boundary to plot.")
        return

    times  = [b[0] for b in boundary]
    prices = [b[1] for b in boundary]

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(times, prices, "-", color=COLORS["boundary"],
            linewidth=2.5, label="Early Exercise Boundary")
    ax.axhline(K, color="#999999", linewidth=1.5,
               linestyle=":", label=f"Strike K = ${K:.0f}")
    ax.fill_between(times, prices, 0,
                    alpha=0.15, color=COLORS["boundary"],
                    label="Early Exercise Region")

    _style_ax(ax,
              f"American {option_type.capitalize()} — Early Exercise Boundary",
              "Time (years)",
              "Critical Stock Price ($)")
    ax.legend(fontsize=10)
    ax.set_xlim(0, T)

    plt.tight_layout()
    path = f"{OUTPUT_DIR}/early_exercise_{option_type}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


def plot_price_surface(S0: float, K: float, r: float,
                       T: float, option_type: str,
                       pricer_fn, lattice_fn, N: int = 100):
    """
    Plot option price as a function of spot price S0
    and volatility sigma — a 2D sensitivity surface.
    """
    from src.blackscholes import black_scholes

    spots  = np.linspace(60, 140, 40)
    sigmas = np.linspace(0.10, 0.50, 40)
    SS, SG = np.meshgrid(spots, sigmas)
    Z = np.zeros_like(SS)

    for i in range(SS.shape[0]):
        for j in range(SS.shape[1]):
            Z[i, j] = black_scholes(SS[i, j], K, r,
                                     SG[i, j], T, option_type)

    fig, ax = plt.subplots(figsize=(9, 6),
                           subplot_kw={"projection": "3d"})
    surf = ax.plot_surface(SS, SG, Z, cmap="RdYlGn",
                           edgecolor="none", alpha=0.9)
    fig.colorbar(surf, ax=ax, shrink=0.5, label="Option Price ($)")

    ax.set_xlabel("Spot Price S₀ ($)", fontsize=10)
    ax.set_ylabel("Volatility σ", fontsize=10)
    ax.set_zlabel("Option Price ($)", fontsize=10)
    ax.set_title(f"{option_type.capitalize()} Option Price Surface\n"
                 f"(Black-Scholes, K={K}, r={r}, T={T})",
                 fontsize=12, fontweight="bold")

    plt.tight_layout()
    path = f"{OUTPUT_DIR}/price_surface_{option_type}.png"
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")
