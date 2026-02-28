"""Tests for simulator module."""

import pytest
import numpy as np
from src.market_making.config import ExperimentConfig
from src.market_making.strategies import SymmetricStrategy, InventoryAwareStrategy
from src.market_making.simulator import (
    MarketMakingSimulator, 
    PathResult, 
    SimulationResult
)


def test_path_result_creation() -> None:
    """Test creating a path result."""
    result = PathResult(
        terminal_wealth=150.0,
        final_inventory=2,
        final_mid_price=100.0,
        total_trades=50
    )
    
    assert result.terminal_wealth == 150.0
    assert result.profit == 150.0
    assert result.final_inventory == 2
    assert result.total_trades == 50


def test_simulation_result_statistics() -> None:
    """Test simulation result statistics calculation."""
    path_results = [
        PathResult(100.0, 0, 100.0, 10),
        PathResult(110.0, 1, 101.0, 12),
        PathResult(90.0, -1, 99.0, 8),
    ]
    
    result = SimulationResult("Test Strategy", path_results)
    
    assert result.mean_profit == pytest.approx(100.0, rel=1e-10)
    assert result.std_profit > 0
    assert result.mean_inventory == pytest.approx(0.0, rel=1e-10)
    assert result.n_paths == 3


def test_simulation_result_summary() -> None:
    """Test simulation result summary."""
    path_results = [
        PathResult(100.0, 0, 100.0, 10),
        PathResult(110.0, 1, 101.0, 12),
    ]
    
    result = SimulationResult("Test", path_results)
    summary = result.summary()
    
    assert "strategy" in summary
    assert "mean_profit" in summary
    assert "std_profit" in summary
    assert summary["n_paths"] == 2


def test_simulator_creation() -> None:
    """Test creating a simulator."""
    config = ExperimentConfig(gamma=0.1)
    simulator = MarketMakingSimulator(config)
    
    assert simulator.config == config


def test_simulate_path_returns_valid_result() -> None:
    """Test that simulate_path returns valid result."""
    config = ExperimentConfig(gamma=0.1, n_paths=1, seed=42)
    simulator = MarketMakingSimulator(config)
    strategy = SymmetricStrategy(half_spread=config.half_spread)
    
    rng = np.random.default_rng(42)
    result = simulator.simulate_path(strategy, rng)
    
    assert isinstance(result, PathResult)
    assert isinstance(result.terminal_wealth, float)
    assert isinstance(result.final_inventory, int)
    assert isinstance(result.total_trades, int)
    assert result.total_trades >= 0


def test_simulate_path_inventory_changes() -> None:
    """Test that inventory changes are integers."""
    config = ExperimentConfig(gamma=0.1, n_paths=1, seed=42, dt=0.001, T=0.1)
    simulator = MarketMakingSimulator(config)
    strategy = SymmetricStrategy(half_spread=config.half_spread)
    
    rng = np.random.default_rng(42)
    result = simulator.simulate_path(strategy, rng)
    
    assert isinstance(result.final_inventory, int)


def test_simulate_runs_multiple_paths() -> None:
    """Test simulating multiple paths."""
    config = ExperimentConfig(gamma=0.1, n_paths=10, seed=42)
    simulator = MarketMakingSimulator(config)
    strategy = SymmetricStrategy(half_spread=config.half_spread)
    
    result = simulator.simulate(strategy)
    
    assert isinstance(result, SimulationResult)
    assert result.n_paths == 10
    assert len(result.path_results) == 10


def test_simulate_uses_seed() -> None:
    """Test that same seed produces same results."""
    config = ExperimentConfig(gamma=0.1, n_paths=5, seed=42)
    simulator = MarketMakingSimulator(config)
    strategy = SymmetricStrategy(half_spread=config.half_spread)
    
    result1 = simulator.simulate(strategy, seed=123)
    result2 = simulator.simulate(strategy, seed=123)
    
    profits1 = [r.profit for r in result1.path_results]
    profits2 = [r.profit for r in result2.path_results]
    
    assert profits1 == profits2


def test_compare_strategies() -> None:
    """Test comparing multiple strategies."""
    config = ExperimentConfig(gamma=0.1, n_paths=10, seed=42)
    simulator = MarketMakingSimulator(config)
    
    strategies = {
        "symmetric": SymmetricStrategy(half_spread=config.half_spread),
        "inventory": InventoryAwareStrategy(
            gamma=config.gamma,
            sigma=config.sigma,
            T=config.T,
            half_spread=config.half_spread
        )
    }
    
    results = simulator.compare_strategies(strategies)
    
    assert len(results) == 2
    assert "symmetric" in results
    assert "inventory" in results
    assert all(isinstance(r, SimulationResult) for r in results.values())


def test_inventory_strategy_reduces_variance() -> None:
    """Test that inventory strategy tends to reduce inventory variance."""
    config = ExperimentConfig(gamma=0.5, n_paths=100, seed=42, dt=0.005, T=0.5)
    simulator = MarketMakingSimulator(config)
    
    symmetric = SymmetricStrategy(half_spread=config.half_spread)
    inventory_aware = InventoryAwareStrategy(
        gamma=config.gamma,
        sigma=config.sigma,
        T=config.T,
        half_spread=config.half_spread
    )
    
    sym_result = simulator.simulate(symmetric, seed=42)
    inv_result = simulator.simulate(inventory_aware, seed=42)
    
    assert inv_result.std_inventory < sym_result.std_inventory * 1.2
