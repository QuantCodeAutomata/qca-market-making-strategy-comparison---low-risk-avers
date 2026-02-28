"""Market making quoting strategies."""

from abc import ABC, abstractmethod
from typing import Tuple
import numpy as np


class QuotingStrategy(ABC):
    """Abstract base class for quoting strategies."""
    
    @abstractmethod
    def get_quotes(
        self, 
        mid_price: float, 
        inventory: int, 
        time: float
    ) -> Tuple[float, float]:
        """Get bid and ask quotes.
        
        Args:
            mid_price: Current mid-price
            inventory: Current inventory position
            time: Current time
            
        Returns:
            Tuple of (bid_price, ask_price)
        """
        pass
    
    @abstractmethod
    def name(self) -> str:
        """Return strategy name."""
        pass


class InventoryAwareStrategy(QuotingStrategy):
    """Inventory-aware strategy using reservation price."""
    
    def __init__(
        self, 
        gamma: float, 
        sigma: float, 
        T: float, 
        half_spread: float
    ):
        """Initialize inventory-aware strategy.
        
        Args:
            gamma: Risk aversion parameter
            sigma: Volatility
            T: Time horizon
            half_spread: Half of the bid-ask spread
        """
        self.gamma = gamma
        self.sigma = sigma
        self.T = T
        self.half_spread = half_spread
        self.sigma_squared = sigma * sigma
    
    def reservation_price(
        self, 
        mid_price: float, 
        inventory: int, 
        time: float
    ) -> float:
        """Calculate reservation price: r = S - q × γ × σ² × (T-t).
        
        Args:
            mid_price: Current mid-price
            inventory: Current inventory position
            time: Current time
            
        Returns:
            Reservation price
        """
        time_to_maturity = self.T - time
        adjustment = inventory * self.gamma * self.sigma_squared * time_to_maturity
        return mid_price - adjustment
    
    def get_quotes(
        self, 
        mid_price: float, 
        inventory: int, 
        time: float
    ) -> Tuple[float, float]:
        """Get quotes around reservation price.
        
        Bid: r - h
        Ask: r + h
        
        Args:
            mid_price: Current mid-price
            inventory: Current inventory position
            time: Current time
            
        Returns:
            Tuple of (bid_price, ask_price)
        """
        r = self.reservation_price(mid_price, inventory, time)
        bid = r - self.half_spread
        ask = r + self.half_spread
        return bid, ask
    
    def name(self) -> str:
        """Return strategy name."""
        return "Inventory-Aware"


class SymmetricStrategy(QuotingStrategy):
    """Symmetric strategy centered at mid-price."""
    
    def __init__(self, half_spread: float):
        """Initialize symmetric strategy.
        
        Args:
            half_spread: Half of the bid-ask spread
        """
        self.half_spread = half_spread
    
    def get_quotes(
        self, 
        mid_price: float, 
        inventory: int, 
        time: float
    ) -> Tuple[float, float]:
        """Get quotes symmetrically around mid-price.
        
        Bid: S - h
        Ask: S + h
        
        Args:
            mid_price: Current mid-price
            inventory: Current inventory position (unused)
            time: Current time (unused)
            
        Returns:
            Tuple of (bid_price, ask_price)
        """
        bid = mid_price - self.half_spread
        ask = mid_price + self.half_spread
        return bid, ask
    
    def name(self) -> str:
        """Return strategy name."""
        return "Symmetric"


def create_strategies(
    gamma: float, 
    sigma: float, 
    T: float, 
    half_spread: float
) -> dict[str, QuotingStrategy]:
    """Create both strategies with same parameters.
    
    Args:
        gamma: Risk aversion parameter
        sigma: Volatility
        T: Time horizon
        half_spread: Half of the bid-ask spread
        
    Returns:
        Dictionary mapping strategy names to strategy instances
    """
    return {
        "inventory_aware": InventoryAwareStrategy(gamma, sigma, T, half_spread),
        "symmetric": SymmetricStrategy(half_spread)
    }
