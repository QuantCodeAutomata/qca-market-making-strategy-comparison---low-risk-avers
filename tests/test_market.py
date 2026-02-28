"""Tests for market dynamics module."""

import pytest
import numpy as np
from src.market_making.market import MidPriceDynamics, ExecutionModel, MarketState


def test_mid_price_dynamics_step() -> None:
    """Test mid-price dynamics produces valid steps."""
    rng = np.random.default_rng(42)
    dynamics = MidPriceDynamics(sigma=2.0, dt=0.005, rng=rng)
    
    current_price = 100.0
    new_price = dynamics.step(current_price)
    
    expected_step = 2.0 * np.sqrt(0.005)
    assert abs(new_price - current_price) == pytest.approx(expected_step, rel=1e-10)


def test_mid_price_dynamics_distribution() -> None:
    """Test mid-price changes follow expected distribution."""
    rng = np.random.default_rng(42)
    dynamics = MidPriceDynamics(sigma=2.0, dt=0.005, rng=rng)
    
    current_price = 100.0
    changes = []
    
    for _ in range(1000):
        new_price = dynamics.step(current_price)
        changes.append(new_price - current_price)
    
    assert abs(np.mean(changes)) < 0.1
    expected_step = 2.0 * np.sqrt(0.005)
    assert all(abs(c) == pytest.approx(expected_step, rel=1e-10) for c in changes)


def test_execution_intensity() -> None:
    """Test execution intensity calculation."""
    model = ExecutionModel(A=140.0, k=1.5, dt=0.005)
    
    intensity_0 = model.intensity(0.0)
    assert intensity_0 == 140.0
    
    intensity_1 = model.intensity(1.0)
    assert intensity_1 == pytest.approx(140.0 * np.exp(-1.5), rel=1e-10)


def test_execution_probability() -> None:
    """Test execution probability calculation."""
    model = ExecutionModel(A=140.0, k=1.5, dt=0.005)
    
    prob = model.execution_probability(0.5)
    expected = 140.0 * np.exp(-1.5 * 0.5) * 0.005
    assert prob == pytest.approx(expected, rel=1e-10)
    assert 0 <= prob <= 1


def test_execution_probability_too_large() -> None:
    """Test that large execution probability raises error."""
    model = ExecutionModel(A=140.0, k=1.5, dt=1.0)
    
    with pytest.raises(ValueError, match="Execution probability.*> 1"):
        model.execution_probability(0.0)


def test_simulate_execution() -> None:
    """Test execution simulation."""
    rng = np.random.default_rng(42)
    model = ExecutionModel(A=140.0, k=1.5, dt=0.005)
    
    results = []
    for _ in range(1000):
        result = model.simulate_execution(0.5, rng)
        results.append(result)
    
    execution_rate = sum(results) / len(results)
    expected_prob = model.execution_probability(0.5)
    
    assert abs(execution_rate - expected_prob) < 0.05


def test_market_state_initialization() -> None:
    """Test market state initialization."""
    state = MarketState(S0=100.0, q0=5)
    
    assert state.mid_price == 100.0
    assert state.inventory == 5
    assert state.cash == 0.0
    assert state.time == 0.0


def test_market_state_update_mid_price() -> None:
    """Test updating mid-price and time."""
    state = MarketState(S0=100.0, q0=0)
    state.update_mid_price(102.0, 0.01)
    
    assert state.mid_price == 102.0
    assert state.time == 0.01


def test_market_state_execute_buy() -> None:
    """Test executing buy order (market maker sells)."""
    state = MarketState(S0=100.0, q0=5)
    state.execute_buy(101.0)
    
    assert state.inventory == 4
    assert state.cash == 101.0


def test_market_state_execute_sell() -> None:
    """Test executing sell order (market maker buys)."""
    state = MarketState(S0=100.0, q0=5)
    state.execute_sell(99.0)
    
    assert state.inventory == 6
    assert state.cash == -99.0


def test_market_state_terminal_wealth() -> None:
    """Test terminal wealth calculation."""
    state = MarketState(S0=100.0, q0=0)
    state.cash = 50.0
    state.inventory = 3
    state.mid_price = 102.0
    
    wealth = state.terminal_wealth()
    assert wealth == pytest.approx(50.0 + 3 * 102.0, rel=1e-10)


def test_market_state_copy() -> None:
    """Test copying market state."""
    state = MarketState(S0=100.0, q0=5)
    state.cash = 50.0
    state.time = 0.5
    state.mid_price = 102.0
    
    state_copy = state.copy()
    
    assert state_copy.mid_price == state.mid_price
    assert state_copy.inventory == state.inventory
    assert state_copy.cash == state.cash
    assert state_copy.time == state.time
    
    state_copy.inventory = 10
    assert state.inventory == 5
