# ============================================================
#  Option Pricing via Markov Chain Lattice
#  Configuration — all model parameters in one place
# ============================================================

# --- Underlying asset parameters ---
S0    = 100.0    # Current stock price ($)
sigma = 0.20     # Annual volatility (20%)
r     = 0.05     # Risk-free rate (5% per year)
T     = 1.0      # Time to expiration (1 year)

# --- Option parameters ---
K     = 100.0    # Strike price ($)
# Option type: "call" or "put"
OPTION_TYPE = "put"

# --- Lattice parameters ---
N     = 200      # Number of time steps (higher = more accurate)

# --- Convergence analysis ---
CONVERGENCE_STEPS = [5, 10, 20, 50, 100, 200, 500]