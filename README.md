# Option Pricing via Markov Chain Lattice

**Author:** Stefanie Samaha  
**Type:** Independent Quantitative Finance Research  

---

## Overview

This project prices **European and American options** using a **binomial lattice** — a discrete Markov chain model of stock price evolution — and benchmarks results against the Black-Scholes closed-form solution.

The core insight: at each node, the stock transitions to one of two states (up or down) with **risk-neutral probabilities** derived from no-arbitrage conditions. Working backwards through the lattice yields the fair option price today.

---

## Key Results

| Model | Price |
|---|---|
| European Put (Lattice, N=200) | $5.5635 |
| American Put (Lattice, N=200) | $6.0864 |
| European Put (Black-Scholes) | $5.5735 |
| Early Exercise Premium | $0.5228 |
| Lattice vs B-S Error | $0.000999 |

Parameters: S₀=100, K=100, σ=20%, r=5%, T=1yr

As N → ∞, the lattice price converges to Black-Scholes, confirming the discrete Markov chain is a valid discretization of geometric Brownian motion.

---

## Results

### Lattice Convergence to Black-Scholes
![Convergence](data/outputs/convergence_put.png)

### American Put — Early Exercise Boundary
![Early Exercise Boundary](data/outputs/early_exercise_put.png)

### Put Option Price Surface (Spot × Volatility)
![Price Surface](data/outputs/price_surface_put.png)

---

## Project Structure

```
option_pricing/
├── src/
│   ├── config.py         # All parameters
│   ├── lattice.py        # Binomial Markov chain construction
│   ├── pricer.py         # European & American backward induction
│   ├── blackscholes.py   # Closed-form benchmark
│   └── visualize.py      # Convergence, boundary, surface plots
├── scripts/
│   └── run.py            # Main script
└── data/outputs/         # Generated figures
```

---

## Theory

### Stock Price as a Markov Chain

At each time step `dt = T/N`, the stock moves:
- **Up** by factor `u = exp(σ√dt)`  
- **Down** by factor `d = 1/u`

Risk-neutral probability of an up move:
```
p = (exp(r·dt) - d) / (u - d)
```

### European Option: Backward Induction

```
Terminal:  V[i,N] = max(K - S[i,N], 0)   (put)
Earlier:   V[i,j] = e^(-r·dt) · (p·V[i+1,j+1] + q·V[i,j+1])
```

### American Option: Dynamic Programming

At every node, take the maximum of continuation vs. immediate exercise:
```
V[i,j] = max(continuation_value, intrinsic_value)
```
This produces the **early exercise boundary** — the critical stock price below which immediate exercise is optimal.

---

## Outputs

- **Convergence plot**: Lattice price vs. N, converging to Black-Scholes
- **Early exercise boundary**: Critical stock price over time for American put
- **Price surface**: Option value across spot prices and volatilities

---

## Run

```bash
pip install -r requirements.txt
python -m scripts.run
```
