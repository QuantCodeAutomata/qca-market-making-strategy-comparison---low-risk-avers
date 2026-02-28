# Market Making Strategy Comparison: Inventory-Aware vs Symmetric Quoting

This project implements and compares two market making strategies under different risk aversion scenarios to validate the variance reduction hypothesis presented in academic research on optimal market making.

## Overview

The project simulates a market maker operating under different risk aversion levels (γ = 0.01, 0.1, 0.5) and compares two quoting strategies:

1. **Inventory-Aware Strategy**: Uses reservation price to adjust quotes based on current inventory position
2. **Symmetric Strategy**: Places quotes symmetrically around mid-price regardless of inventory

## Research Objectives

- Test whether inventory-aware quoting reduces P&L variance compared to symmetric quoting
- Measure reduction in terminal inventory variance for inventory-aware strategy
- Validate convergence of strategies as risk aversion approaches zero
- Demonstrate the risk-return trade-off across different risk aversion levels

## Experiments

### Experiment 1: Low Risk Aversion (γ=0.01)
- **Objective**: Validate strategy convergence under low risk aversion
- **Expected Outcome**: Strategies should be similar with minimal variance difference

### Experiment 2: Medium Risk Aversion (γ=0.1)
- **Objective**: Demonstrate clear differentiation between strategies
- **Expected Outcome**: Significant variance reduction with inventory-aware strategy

### Experiment 3: High Risk Aversion (γ=0.5)
- **Objective**: Validate maximum variance reduction
- **Expected Outcome**: Strongest inventory control but largest profit sacrifice

## Simulation Parameters

- **Mid-price**: S₀ = 100
- **Volatility**: σ = 2
- **Time Horizon**: T = 1
- **Time Step**: dt = 0.005 (200 steps)
- **Intensity Parameters**: A = 140, k = 1.5
- **Initial Inventory**: q₀ = 0
- **Monte Carlo Paths**: 1000

## Mathematical Framework

### Mid-Price Dynamics
```
S(t+dt) = S(t) + σ√dt × ε, where ε ∈ {+1,-1} equiprobable
```

### Execution Intensity
```
λ(δ) = A × exp(-k × δ)
```

### Reservation Price
```
r(S,q,t) = S - q × γ × σ² × (T-t)
```

### Quote Placement
- **Inventory-Aware**: p^b = r - h, p^a = r + h
- **Symmetric**: p^b = S - h, p^a = S + h

where h = spread/2 = (1/γ) × ln(1 + γ/k)

## Installation

```bash
# Clone the repository
git clone https://github.com/QuantCodeAutomata/qca-market-making-strategy-comparison---low-risk-avers.git
cd qca-market-making-strategy-comparison---low-risk-avers

# Install dependencies
pip install -e .

# Install development dependencies
pip install -e ".[dev]"
```

## Usage

### Run All Experiments

```python
from src.market_making.experiments import run_all_experiments

results = run_all_experiments()
```

### Run Individual Experiment

```python
from src.market_making.experiments import run_experiment
from src.market_making.config import ExperimentConfig

config = ExperimentConfig(
    gamma=0.1,
    S0=100.0,
    sigma=2.0,
    T=1.0,
    dt=0.005,
    A=140.0,
    k=1.5,
    q0=0,
    n_paths=1000,
    seed=42
)

results = run_experiment(config)
print(results.summary())
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src/market_making --cov-report=html
```

## Project Structure

```
.
├── src/
│   └── market_making/
│       ├── __init__.py
│       ├── config.py           # Experiment configuration
│       ├── market.py           # Market dynamics and execution
│       ├── strategies.py       # Trading strategies
│       ├── simulator.py        # Monte Carlo simulation
│       ├── experiments.py      # Experiment orchestration
│       └── analysis.py         # Results analysis and visualization
├── tests/
│   ├── __init__.py
│   ├── test_market.py
│   ├── test_strategies.py
│   ├── test_simulator.py
│   └── test_experiments.py
├── results/                    # Generated results and plots
├── pyproject.toml
├── README.md
└── .gitignore
```

## Results

Results are automatically generated and saved to the `results/` directory:
- `experiment_1_results.csv`: Low risk aversion results
- `experiment_2_results.csv`: Medium risk aversion results
- `experiment_3_results.csv`: High risk aversion results
- `comparison_table.csv`: Summary statistics across all experiments
- Various plots showing P&L distributions, inventory paths, and strategy comparisons

## Key Findings

The experiments demonstrate that:
1. Inventory-aware strategies consistently reduce P&L and inventory variance
2. The variance reduction is most pronounced at higher risk aversion levels
3. Higher risk aversion leads to greater profit sacrifice but stronger risk control
4. Strategies converge as risk aversion approaches zero

## License

MIT License

## References

This implementation is based on academic research in optimal market making with inventory risk management.
