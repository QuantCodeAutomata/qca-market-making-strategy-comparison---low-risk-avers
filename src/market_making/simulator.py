"""Monte Carlo simulation engine for market making strategies."""

import numpy as np
from typing import List, Dict
from dataclasses import dataclass

from .config import ExperimentConfig
from .market import MidPriceDynamics, ExecutionModel, MarketState
from .strategies import QuotingStrategy


@dataclass
class PathResult:
    """Results from a single simulation path."""
    
    terminal_wealth: float
    final_inventory: int
    final_mid_price: float
    total_trades: int
    
    @property
    def profit(self) -> float:
        """Alias for terminal wealth."""
        return self.terminal_wealth


class SimulationResult:
    """Aggregated results from multiple simulation paths."""
    
    def __init__(self, strategy_name: str, path_results: List[PathResult]):
        """Initialize simulation result.
        
        Args:
            strategy_name: Name of the strategy
            path_results: List of results from individual paths
        """
        self.strategy_name = strategy_name
        self.path_results = path_results
        self.n_paths = len(path_results)
        
        profits = np.array([r.profit for r in path_results])
        inventories = np.array([r.final_inventory for r in path_results])
        
        self.mean_profit = float(np.mean(profits))
        self.std_profit = float(np.std(profits, ddof=1))
        self.mean_inventory = float(np.mean(inventories))
        self.std_inventory = float(np.std(inventories, ddof=1))
        self.mean_trades = float(np.mean([r.total_trades for r in path_results]))
    
    def summary(self) -> Dict[str, float]:
        """Get summary statistics.
        
        Returns:
            Dictionary of summary statistics
        """
        return {
            "strategy": self.strategy_name,
            "mean_profit": self.mean_profit,
            "std_profit": self.std_profit,
            "mean_final_inventory": self.mean_inventory,
            "std_final_inventory": self.std_inventory,
            "mean_trades": self.mean_trades,
            "n_paths": self.n_paths
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return (
            f"SimulationResult(strategy='{self.strategy_name}', "
            f"mean_profit={self.mean_profit:.2f}, "
            f"std_profit={self.std_profit:.2f}, "
            f"mean_inventory={self.mean_inventory:.2f}, "
            f"std_inventory={self.std_inventory:.2f})"
        )


class MarketMakingSimulator:
    """Simulator for market making strategies."""
    
    def __init__(self, config: ExperimentConfig):
        """Initialize simulator.
        
        Args:
            config: Experiment configuration
        """
        self.config = config
    
    def simulate_path(
        self, 
        strategy: QuotingStrategy, 
        rng: np.random.Generator
    ) -> PathResult:
        """Simulate a single path for a given strategy.
        
        Args:
            strategy: Quoting strategy to use
            rng: Random number generator
            
        Returns:
            PathResult containing terminal values
        """
        price_dynamics = MidPriceDynamics(
            self.config.sigma, 
            self.config.dt, 
            rng
        )
        execution_model = ExecutionModel(
            self.config.A, 
            self.config.k, 
            self.config.dt
        )
        
        state = MarketState(self.config.S0, self.config.q0)
        total_trades = 0
        
        for _ in range(self.config.n_steps):
            bid, ask = strategy.get_quotes(
                state.mid_price, 
                state.inventory, 
                state.time
            )
            
            bid_spread = state.mid_price - bid
            ask_spread = ask - state.mid_price
            
            if bid_spread < 0 or ask_spread < 0:
                bid_spread = max(0.0, bid_spread)
                ask_spread = max(0.0, ask_spread)
            
            bid_executed = execution_model.simulate_execution(bid_spread, rng)
            ask_executed = execution_model.simulate_execution(ask_spread, rng)
            
            if bid_executed:
                state.execute_sell(bid)
                total_trades += 1
            
            if ask_executed:
                state.execute_buy(ask)
                total_trades += 1
            
            new_price = price_dynamics.step(state.mid_price)
            state.update_mid_price(new_price, self.config.dt)
        
        return PathResult(
            terminal_wealth=state.terminal_wealth(),
            final_inventory=state.inventory,
            final_mid_price=state.mid_price,
            total_trades=total_trades
        )
    
    def simulate(
        self, 
        strategy: QuotingStrategy, 
        seed: int | None = None
    ) -> SimulationResult:
        """Run Monte Carlo simulation for a strategy.
        
        Args:
            strategy: Quoting strategy to simulate
            seed: Random seed (uses config seed if None)
            
        Returns:
            SimulationResult with aggregated statistics
        """
        if seed is None:
            seed = self.config.seed
        
        rng = np.random.default_rng(seed)
        
        path_results = []
        for _ in range(self.config.n_paths):
            result = self.simulate_path(strategy, rng)
            path_results.append(result)
        
        return SimulationResult(strategy.name(), path_results)
    
    def compare_strategies(
        self, 
        strategies: Dict[str, QuotingStrategy]
    ) -> Dict[str, SimulationResult]:
        """Compare multiple strategies using same random sequences.
        
        Args:
            strategies: Dictionary of strategies to compare
            
        Returns:
            Dictionary mapping strategy names to their results
        """
        results = {}
        
        for name, strategy in strategies.items():
            result = self.simulate(strategy)
            results[name] = result
        
        return results
