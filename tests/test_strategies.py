"""Tests for trading strategies module."""

import pytest
from src.market_making.strategies import (
    InventoryAwareStrategy, 
    SymmetricStrategy, 
    create_strategies
)


def test_inventory_aware_reservation_price_zero_inventory() -> None:
    """Test reservation price with zero inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    r = strategy.reservation_price(mid_price=100.0, inventory=0, time=0.0)
    assert r == pytest.approx(100.0, rel=1e-10)


def test_inventory_aware_reservation_price_positive_inventory() -> None:
    """Test reservation price with positive inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    r = strategy.reservation_price(mid_price=100.0, inventory=5, time=0.0)
    expected = 100.0 - 5 * 0.1 * 4.0 * 1.0
    assert r == pytest.approx(expected, rel=1e-10)


def test_inventory_aware_reservation_price_negative_inventory() -> None:
    """Test reservation price with negative inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    r = strategy.reservation_price(mid_price=100.0, inventory=-5, time=0.0)
    expected = 100.0 - (-5) * 0.1 * 4.0 * 1.0
    assert r == pytest.approx(expected, rel=1e-10)


def test_inventory_aware_reservation_price_time_decay() -> None:
    """Test reservation price adjusts with time."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    r_early = strategy.reservation_price(mid_price=100.0, inventory=5, time=0.0)
    r_late = strategy.reservation_price(mid_price=100.0, inventory=5, time=0.5)
    
    assert abs(r_early - 100.0) > abs(r_late - 100.0)


def test_inventory_aware_get_quotes_zero_inventory() -> None:
    """Test quotes with zero inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    bid, ask = strategy.get_quotes(mid_price=100.0, inventory=0, time=0.0)
    
    assert bid == pytest.approx(99.5, rel=1e-10)
    assert ask == pytest.approx(100.5, rel=1e-10)
    assert ask - bid == pytest.approx(1.0, rel=1e-10)


def test_inventory_aware_get_quotes_positive_inventory() -> None:
    """Test quotes shift down with positive inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    bid, ask = strategy.get_quotes(mid_price=100.0, inventory=5, time=0.0)
    
    r = 100.0 - 5 * 0.1 * 4.0 * 1.0
    assert bid == pytest.approx(r - 0.5, rel=1e-10)
    assert ask == pytest.approx(r + 0.5, rel=1e-10)
    assert ask - bid == pytest.approx(1.0, rel=1e-10)


def test_inventory_aware_get_quotes_negative_inventory() -> None:
    """Test quotes shift up with negative inventory."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    bid, ask = strategy.get_quotes(mid_price=100.0, inventory=-5, time=0.0)
    
    r = 100.0 - (-5) * 0.1 * 4.0 * 1.0
    assert bid == pytest.approx(r - 0.5, rel=1e-10)
    assert ask == pytest.approx(r + 0.5, rel=1e-10)
    assert ask - bid == pytest.approx(1.0, rel=1e-10)


def test_inventory_aware_name() -> None:
    """Test strategy name."""
    strategy = InventoryAwareStrategy(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    assert strategy.name() == "Inventory-Aware"


def test_symmetric_get_quotes() -> None:
    """Test symmetric quotes."""
    strategy = SymmetricStrategy(half_spread=0.5)
    
    bid, ask = strategy.get_quotes(mid_price=100.0, inventory=0, time=0.0)
    
    assert bid == pytest.approx(99.5, rel=1e-10)
    assert ask == pytest.approx(100.5, rel=1e-10)


def test_symmetric_ignores_inventory() -> None:
    """Test that symmetric strategy ignores inventory."""
    strategy = SymmetricStrategy(half_spread=0.5)
    
    bid_0, ask_0 = strategy.get_quotes(mid_price=100.0, inventory=0, time=0.0)
    bid_5, ask_5 = strategy.get_quotes(mid_price=100.0, inventory=5, time=0.0)
    bid_neg, ask_neg = strategy.get_quotes(mid_price=100.0, inventory=-5, time=0.0)
    
    assert bid_0 == bid_5 == bid_neg
    assert ask_0 == ask_5 == ask_neg


def test_symmetric_ignores_time() -> None:
    """Test that symmetric strategy ignores time."""
    strategy = SymmetricStrategy(half_spread=0.5)
    
    bid_0, ask_0 = strategy.get_quotes(mid_price=100.0, inventory=0, time=0.0)
    bid_5, ask_5 = strategy.get_quotes(mid_price=100.0, inventory=0, time=0.5)
    
    assert bid_0 == bid_5
    assert ask_0 == ask_5


def test_symmetric_name() -> None:
    """Test strategy name."""
    strategy = SymmetricStrategy(half_spread=0.5)
    assert strategy.name() == "Symmetric"


def test_create_strategies() -> None:
    """Test creating both strategies."""
    strategies = create_strategies(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.5)
    
    assert len(strategies) == 2
    assert "inventory_aware" in strategies
    assert "symmetric" in strategies
    
    assert isinstance(strategies["inventory_aware"], InventoryAwareStrategy)
    assert isinstance(strategies["symmetric"], SymmetricStrategy)


def test_spread_consistency() -> None:
    """Test that both strategies use same spread."""
    strategies = create_strategies(gamma=0.1, sigma=2.0, T=1.0, half_spread=0.645)
    
    inv_bid, inv_ask = strategies["inventory_aware"].get_quotes(100.0, 0, 0.0)
    sym_bid, sym_ask = strategies["symmetric"].get_quotes(100.0, 0, 0.0)
    
    inv_spread = inv_ask - inv_bid
    sym_spread = sym_ask - sym_bid
    
    assert inv_spread == pytest.approx(sym_spread, rel=1e-10)
