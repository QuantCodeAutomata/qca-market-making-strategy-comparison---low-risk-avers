"""Tests for experiments module."""

import pytest
from pathlib import Path
from src.market_making.config import ExperimentConfig
from src.market_making.experiments import run_experiment
from src.market_making.simulator import SimulationResult


def test_run_experiment() -> None:
    """Test running a single experiment."""
    config = ExperimentConfig(gamma=0.1, n_paths=10, seed=42)
    results = run_experiment(config)
    
    assert len(results) == 2
    assert "inventory_aware" in results
    assert "symmetric" in results
    
    assert isinstance(results["inventory_aware"], SimulationResult)
    assert isinstance(results["symmetric"], SimulationResult)


def test_experiment_results_valid() -> None:
    """Test that experiment results are valid."""
    config = ExperimentConfig(gamma=0.1, n_paths=10, seed=42)
    results = run_experiment(config)
    
    for result in results.values():
        assert result.n_paths == 10
        assert result.mean_profit is not None
        assert result.std_profit >= 0
        assert result.mean_trades >= 0


def test_experiment_gamma_01() -> None:
    """Test experiment with gamma=0.01."""
    config = ExperimentConfig(gamma=0.01, n_paths=50, seed=42)
    results = run_experiment(config)
    
    inv_result = results["inventory_aware"]
    sym_result = results["symmetric"]
    
    assert inv_result.mean_profit is not None
    assert sym_result.mean_profit is not None


def test_experiment_gamma_05() -> None:
    """Test experiment with gamma=0.5."""
    config = ExperimentConfig(gamma=0.5, n_paths=50, seed=42)
    results = run_experiment(config)
    
    inv_result = results["inventory_aware"]
    sym_result = results["symmetric"]
    
    assert inv_result.std_inventory < sym_result.std_inventory * 1.5


def test_spread_calculations() -> None:
    """Test that spread calculations are correct for each gamma."""
    import numpy as np
    
    test_cases = [
        (0.01, 1.5, 1.33),
        (0.1, 1.5, 1.29),
        (0.5, 1.5, 1.15),
    ]
    
    for gamma, k, expected_spread in test_cases:
        config = ExperimentConfig(gamma=gamma, k=k)
        calculated_spread = (2.0 / gamma) * np.log(1.0 + gamma / k)
        
        assert abs(config.spread - expected_spread) < 0.01
        assert abs(calculated_spread - expected_spread) < 0.01
