"""Market dynamics and execution models."""

import numpy as np
from typing import Tuple


class MidPriceDynamics:
    """Mid-price dynamics model: S(t+dt) = S(t) + σ√dt × ε."""
    
    def __init__(self, sigma: float, dt: float, rng: np.random.Generator):
        """Initialize mid-price dynamics.
        
        Args:
            sigma: Volatility parameter
            dt: Time step size
            rng: Random number generator
        """
        self.sigma = sigma
        self.dt = dt
        self.rng = rng
        self.step_size = sigma * np.sqrt(dt)
    
    def step(self, current_price: float) -> float:
        """Simulate one step of mid-price evolution.
        
        Args:
            current_price: Current mid-price
            
        Returns:
            New mid-price after one time step
        """
        epsilon = self.rng.choice([-1.0, 1.0])
        return current_price + self.step_size * epsilon


class ExecutionModel:
    """Execution intensity model: λ(δ) = A × exp(-k × δ)."""
    
    def __init__(self, A: float, k: float, dt: float):
        """Initialize execution model.
        
        Args:
            A: Baseline intensity parameter
            k: Spread sensitivity parameter
            dt: Time step size
        """
        self.A = A
        self.k = k
        self.dt = dt
    
    def intensity(self, spread: float) -> float:
        """Calculate execution intensity for given spread.
        
        Args:
            spread: Half-spread from mid-price (δ)
            
        Returns:
            Execution intensity λ(δ)
        """
        return self.A * np.exp(-self.k * spread)
    
    def execution_probability(self, spread: float) -> float:
        """Calculate execution probability for one time step.
        
        Args:
            spread: Half-spread from mid-price
            
        Returns:
            Probability of execution in dt: λ(δ) × dt
        """
        prob = self.intensity(spread) * self.dt
        if prob > 1.0:
            raise ValueError(
                f"Execution probability {prob:.4f} > 1. "
                f"Reduce dt or adjust parameters."
            )
        return prob
    
    def simulate_execution(
        self, 
        spread: float, 
        rng: np.random.Generator
    ) -> bool:
        """Simulate whether execution occurs.
        
        Args:
            spread: Half-spread from mid-price
            rng: Random number generator
            
        Returns:
            True if execution occurs, False otherwise
        """
        prob = self.execution_probability(spread)
        return rng.random() < prob


class MarketState:
    """Tracks the state of market maker's position."""
    
    def __init__(self, S0: float, q0: int):
        """Initialize market state.
        
        Args:
            S0: Initial mid-price
            q0: Initial inventory
        """
        self.mid_price = S0
        self.inventory = q0
        self.cash = 0.0
        self.time = 0.0
    
    def update_mid_price(self, new_price: float, dt: float) -> None:
        """Update mid-price and time.
        
        Args:
            new_price: New mid-price
            dt: Time increment
        """
        self.mid_price = new_price
        self.time += dt
    
    def execute_buy(self, price: float) -> None:
        """Execute a buy order (market maker sells).
        
        Args:
            price: Execution price (ask price)
        """
        self.inventory -= 1
        self.cash += price
    
    def execute_sell(self, price: float) -> None:
        """Execute a sell order (market maker buys).
        
        Args:
            price: Execution price (bid price)
        """
        self.inventory += 1
        self.cash -= price
    
    def terminal_wealth(self) -> float:
        """Calculate terminal wealth: X_T + q_T × S_T.
        
        Returns:
            Total wealth including cash and marked-to-market inventory
        """
        return self.cash + self.inventory * self.mid_price
    
    def copy(self) -> 'MarketState':
        """Create a copy of current state.
        
        Returns:
            New MarketState instance with same values
        """
        new_state = MarketState(self.mid_price, self.inventory)
        new_state.cash = self.cash
        new_state.time = self.time
        return new_state
