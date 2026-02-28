"""Tests for configuration module."""

import pytest
import numpy as np
from src.market_making.config import ExperimentConfig, get_experiment_configs


def test_experiment_config_creation() -> None:
    """Test creating a valid configuration."""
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
    
    assert config.gamma == 0.1
    assert config.S0 == 100.0
    assert config.sigma == 2.0


def test_n_steps_calculation() -> None:
    """Test number of steps calculation."""
    config = ExperimentConfig(gamma=0.1, T=1.0, dt=0.005)
    assert config.n_steps == 200


def test_half_spread_calculation() -> None:
    """Test half spread calculation."""
    config = ExperimentConfig(gamma=0.1, k=1.5)
    expected = (1.0 / 0.1) * np.log(1.0 + 0.1 / 1.5)
    assert abs(config.half_spread - expected) < 1e-10


def test_spread_calculation() -> None:
    """Test full spread calculation."""
    config = ExperimentConfig(gamma=0.1, k=1.5)
    assert abs(config.spread - 2.0 * config.half_spread) < 1e-10


def test_invalid_gamma() -> None:
    """Test that invalid gamma raises error."""
    with pytest.raises(ValueError, match="Risk aversion gamma must be positive"):
        ExperimentConfig(gamma=-0.1)
    
    with pytest.raises(ValueError, match="Risk aversion gamma must be positive"):
        ExperimentConfig(gamma=0.0)


def test_invalid_sigma() -> None:
    """Test that invalid sigma raises error."""
    with pytest.raises(ValueError, match="Volatility sigma must be positive"):
        ExperimentConfig(gamma=0.1, sigma=-1.0)


def test_invalid_time_horizon() -> None:
    """Test that invalid T raises error."""
    with pytest.raises(ValueError, match="Time horizon T must be positive"):
        ExperimentConfig(gamma=0.1, T=-1.0)


def test_invalid_dt() -> None:
    """Test that invalid dt raises error."""
    with pytest.raises(ValueError, match="Time step dt must be positive"):
        ExperimentConfig(gamma=0.1, dt=-0.01)
    
    with pytest.raises(ValueError, match="less than T"):
        ExperimentConfig(gamma=0.1, T=1.0, dt=2.0)


def test_get_experiment_configs() -> None:
    """Test getting all experiment configurations."""
    configs = get_experiment_configs()
    
    assert len(configs) == 3
    assert "exp_1" in configs
    assert "exp_2" in configs
    assert "exp_3" in configs
    
    assert configs["exp_1"].gamma == 0.01
    assert configs["exp_2"].gamma == 0.1
    assert configs["exp_3"].gamma == 0.5
    
    for config in configs.values():
        assert config.S0 == 100.0
        assert config.sigma == 2.0
        assert config.T == 1.0
        assert config.dt == 0.005
        assert config.n_paths == 1000
