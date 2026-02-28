"""Experiment configuration and parameters."""

from dataclasses import dataclass
import numpy as np


@dataclass
class ExperimentConfig:
    """Configuration for market making experiments."""
    
    gamma: float
    S0: float = 100.0
    sigma: float = 2.0
    T: float = 1.0
    dt: float = 0.005
    A: float = 140.0
    k: float = 1.5
    q0: int = 0
    n_paths: int = 1000
    seed: int = 42
    
    @property
    def n_steps(self) -> int:
        """Number of time steps in simulation."""
        return int(self.T / self.dt)
    
    @property
    def half_spread(self) -> float:
        """Half spread h = (1/γ) × ln(1 + γ/k)."""
        return (1.0 / self.gamma) * np.log(1.0 + self.gamma / self.k)
    
    @property
    def spread(self) -> float:
        """Full spread = 2h."""
        return 2.0 * self.half_spread
    
    def __post_init__(self) -> None:
        """Validate configuration parameters."""
        if self.gamma <= 0:
            raise ValueError("Risk aversion gamma must be positive")
        if self.sigma <= 0:
            raise ValueError("Volatility sigma must be positive")
        if self.T <= 0:
            raise ValueError("Time horizon T must be positive")
        if self.dt <= 0 or self.dt > self.T:
            raise ValueError("Time step dt must be positive and less than T")
        if self.A <= 0:
            raise ValueError("Intensity parameter A must be positive")
        if self.k <= 0:
            raise ValueError("Intensity parameter k must be positive")
        if self.n_paths <= 0:
            raise ValueError("Number of paths must be positive")


def get_experiment_configs() -> dict[str, ExperimentConfig]:
    """Get configurations for all three experiments."""
    return {
        "exp_1": ExperimentConfig(
            gamma=0.01,
            S0=100.0,
            sigma=2.0,
            T=1.0,
            dt=0.005,
            A=140.0,
            k=1.5,
            q0=0,
            n_paths=1000,
            seed=42
        ),
        "exp_2": ExperimentConfig(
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
        ),
        "exp_3": ExperimentConfig(
            gamma=0.5,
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
    }
