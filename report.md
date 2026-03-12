# Option Pricing via Markov Chain Lattice
### A Quantitative Finance Research Report
**Author:** Stefanie Samaha  
**Type:** Independent Research  

---

## 1. Introduction

Options are financial contracts that give the holder the right — but not the obligation — to buy or sell an asset at a predetermined price (the *strike* K) on or before a specified date (the *expiration* T). Pricing them fairly is one of the central problems of quantitative finance.

This project prices European and American options using a **binomial lattice** — a discrete-time Markov chain model of stock price evolution. The key question is: *what is the fair value of an option today, given uncertainty about where the stock price will be in the future?*

The answer lies in **no-arbitrage pricing**: instead of forecasting where the stock will go, we find the unique price that prevents any risk-free profit opportunity from existing in the market.

---

## 2. The Markov Chain Model

### 2.1 Stock Price as a Markov Chain

We model the stock price as a **discrete-time Markov chain** on a recombining binomial lattice. At each time step `dt = T/N`, the stock can move to exactly one of two states:

- **Up** by factor `u = exp(σ√dt)`
- **Down** by factor `d = 1/u`

The Markov property holds: the stock price at the next step depends only on the current price, not on the path that led there. This makes the lattice computationally tractable — N steps produce only N+1 terminal nodes rather than 2^N.

### 2.2 Risk-Neutral Probabilities

The transition probabilities are not estimated from historical data. Instead, they are derived from the **no-arbitrage condition**: the expected return on the stock under these probabilities must equal the risk-free rate r.

This yields the risk-neutral up probability:

```
p = (exp(r · dt) - d) / (u - d)
q = 1 - p
```

These probabilities define a **risk-neutral measure** Q under which all discounted asset prices are martingales. Pricing under Q is equivalent to pricing by no-arbitrage — the foundational result of modern derivatives theory (Harrison & Kreps, 1979).

### 2.3 Lattice Construction

The stock price at node (i, j) — i up-moves after j time steps — is:

```
S[i, j] = S0 · u^i · d^(j-i)
```

The recombining structure (u · d = 1) means an up move followed by a down move returns to the same price as down then up. This collapses the exponential tree into a polynomial one.

---

## 3. Option Pricing by Backward Induction

### 3.1 European Options

A European option can only be exercised at expiration T. Pricing proceeds by **backward induction** through the lattice:

**Terminal condition** (at step N):
```
V[i, N] = max(K - S[i,N], 0)    (put)
V[i, N] = max(S[i,N] - K, 0)    (call)
```

**Backward recursion** (at each earlier step):
```
V[i, j] = e^(-r·dt) · (p · V[i+1, j+1] + q · V[i, j+1])
```

This is the **discounted expected payoff** under the risk-neutral measure — a direct application of the martingale pricing formula.

### 3.2 American Options

An American option can be exercised at any time up to expiration. At every node, the holder chooses optimally between:

- **Continuing** to hold (continuation value, same as European)
- **Exercising immediately** (intrinsic value)

The pricing rule becomes:

```
V[i, j] = max(continuation_value, intrinsic_value)
```

This is **dynamic programming on the Markov chain** — the Bellman optimality principle applied to an optimal stopping problem. The American option is always worth at least as much as the European equivalent; the difference is the *early exercise premium*.

### 3.3 Early Exercise Boundary

The early exercise boundary is the critical stock price S*(t) below which immediate exercise of a put is optimal at time t. It satisfies:

```
intrinsic_value > continuation_value  ⟺  S < S*(t)
```

As t → T, S*(t) → K from below. As t → 0, S*(t) decreases because more time means more option value from waiting. The boundary is computed at every lattice step and plotted as a function of time.

---

## 4. Black-Scholes Benchmark

In continuous time (N → ∞), the binomial model converges to geometric Brownian motion:

```
dS = μS dt + σS dW
```

The Black-Scholes closed-form solution for a European option is:

```
Call:  C = S0·N(d1) - K·e^(-rT)·N(d2)
Put:   P = K·e^(-rT)·N(-d2) - S0·N(-d1)

where:
  d1 = [ln(S0/K) + (r + σ²/2)·T] / (σ√T)
  d2 = d1 - σ√T
  N(·) = cumulative standard normal CDF
```

We use this as **ground truth** to validate lattice convergence. There is no closed-form solution for American options — the lattice is one of the standard methods used in practice.

---

## 5. Results

### 5.1 Pricing Results (N = 200)

| Model | Price |
|---|---|
| European Put (Lattice) | $5.5635 |
| American Put (Lattice) | $6.0864 |
| European Put (Black-Scholes) | $5.5735 |
| **Early Exercise Premium** | **$0.5228** |
| Lattice vs B-S Error | $0.000999 |

*Parameters: S₀ = $100, K = $100, σ = 20%, r = 5%, T = 1 year*

The American put is worth **$0.52 more** than the European put. This premium reflects the value of the right to exercise early — particularly valuable for deep in-the-money puts where the time value of waiting is outweighed by the benefit of receiving cash immediately.

### 5.2 Convergence Analysis

![Convergence](data/outputs/convergence_put.png)

The European lattice price converges monotonically to the Black-Scholes value as N increases, confirming the discrete Markov chain is a valid discretization of geometric Brownian motion. At N = 200 the error is less than $0.001 — well within any practical tolerance.

The American price converges to a value strictly above Black-Scholes, as expected: the early exercise premium has no closed-form equivalent.

### 5.3 Early Exercise Boundary

![Early Exercise Boundary](data/outputs/early_exercise_put.png)

The boundary S*(t) declines smoothly from ~$81 near expiration to near zero far from expiration. The shaded region is the **early exercise region**: if the stock price falls below S*(t) at time t, the rational holder exercises immediately rather than waiting.

The shape is intuitive: close to expiration, even a moderately in-the-money put should be exercised because there is little time value left. Far from expiration, the stock must be very deep in-the-money before early exercise is worthwhile.

### 5.4 Price Surface

![Price Surface](data/outputs/price_surface_put.png)

The put price surface over spot price S₀ ∈ [$60, $140] and volatility σ ∈ [10%, 50%] shows two key relationships:

- **As S₀ decreases**, put value increases (the stock is deeper in-the-money)
- **As σ increases**, put value increases (higher volatility = higher option value, regardless of direction — this is *vega*)

The surface curvature reflects *gamma* — the convexity of the option payoff with respect to the underlying price.

---

## 6. Discussion

### Why Risk-Neutral Probabilities?

The risk-neutral probabilities p and q are not forecasts of where the stock will go. They are the unique probabilities that make the discounted stock price a martingale under no-arbitrage. The real-world drift μ is irrelevant to option pricing — what matters is the volatility σ and the risk-free rate r.

This is the deep insight of Black-Scholes-Merton: in a complete market, the option price is determined entirely by hedging arguments, not by investor risk preferences.

### Limitations

This implementation makes several simplifying assumptions:
- **No dividends** — the stock pays no dividends over the option's life
- **Constant volatility** — σ does not change over time (real markets exhibit *volatility smiles*)
- **Constant risk-free rate** — r is deterministic
- **No transaction costs** — continuous rebalancing is assumed costless

Extensions could include stochastic volatility (Heston model), jump-diffusion processes (Merton 1976), or interest rate trees for bond options.

---

## 7. Conclusion

The binomial lattice provides an elegant and flexible framework for option pricing. By modeling stock price evolution as a discrete Markov chain with risk-neutral transition probabilities, we recover the Black-Scholes price in the limit while also handling American options — for which no closed-form solution exists.

The early exercise premium of $0.52 on a standard at-the-money put demonstrates the real economic value of the American feature, and the convergence analysis validates the lattice as a robust numerical method.

---

## References

- Black, F. & Scholes, M. (1973). *The Pricing of Options and Corporate Liabilities*. Journal of Political Economy.
- Cox, J., Ross, S. & Rubinstein, M. (1979). *Option Pricing: A Simplified Approach*. Journal of Financial Economics.
- Harrison, J.M. & Kreps, D. (1979). *Martingales and Arbitrage in Multiperiod Securities Markets*. Journal of Economic Theory.
- Hull, J. (2022). *Options, Futures, and Other Derivatives* (11th ed.). Pearson.
- Shreve, S. (2004). *Stochastic Calculus for Finance I: The Binomial Asset Pricing Model*. Springer.
