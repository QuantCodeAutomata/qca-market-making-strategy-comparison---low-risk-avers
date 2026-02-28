"""Analysis and visualization of simulation results."""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List
from pathlib import Path

from .simulator import SimulationResult


class ResultsAnalyzer:
    """Analyzer for simulation results."""
    
    def __init__(self, results: Dict[str, SimulationResult]):
        """Initialize analyzer.
        
        Args:
            results: Dictionary mapping strategy names to results
        """
        self.results = results
    
    def create_comparison_table(self) -> pd.DataFrame:
        """Create comparison table of strategy statistics.
        
        Returns:
            DataFrame with comparison statistics
        """
        data = []
        for name, result in self.results.items():
            summary = result.summary()
            data.append(summary)
        
        df = pd.DataFrame(data)
        return df
    
    def print_summary(self) -> None:
        """Print formatted summary of results."""
        df = self.create_comparison_table()
        print("\n" + "="*80)
        print("SIMULATION RESULTS SUMMARY")
        print("="*80)
        print(f"\nNumber of paths: {df['n_paths'].iloc[0]:.0f}")
        print(f"\n{df.to_string(index=False)}")
        print("="*80 + "\n")
    
    def plot_profit_distributions(
        self, 
        save_path: Path | None = None
    ) -> None:
        """Plot profit distributions for all strategies.
        
        Args:
            save_path: Path to save plot (displays if None)
        """
        fig, axes = plt.subplots(1, len(self.results), figsize=(12, 4))
        
        if len(self.results) == 1:
            axes = [axes]
        
        for ax, (name, result) in zip(axes, self.results.items()):
            profits = [r.profit for r in result.path_results]
            ax.hist(profits, bins=50, alpha=0.7, edgecolor='black')
            ax.set_title(f"{name}\nMean={result.mean_profit:.2f}, Std={result.std_profit:.2f}")
            ax.set_xlabel("Terminal Profit")
            ax.set_ylabel("Frequency")
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
        else:
            plt.show()
    
    def plot_inventory_distributions(
        self, 
        save_path: Path | None = None
    ) -> None:
        """Plot final inventory distributions for all strategies.
        
        Args:
            save_path: Path to save plot (displays if None)
        """
        fig, axes = plt.subplots(1, len(self.results), figsize=(12, 4))
        
        if len(self.results) == 1:
            axes = [axes]
        
        for ax, (name, result) in zip(axes, self.results.items()):
            inventories = [r.final_inventory for r in result.path_results]
            ax.hist(inventories, bins=50, alpha=0.7, edgecolor='black')
            ax.set_title(f"{name}\nMean={result.mean_inventory:.2f}, Std={result.std_inventory:.2f}")
            ax.set_xlabel("Final Inventory")
            ax.set_ylabel("Frequency")
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
        else:
            plt.show()
    
    def plot_comparison_bars(
        self, 
        save_path: Path | None = None
    ) -> None:
        """Create bar chart comparing strategies.
        
        Args:
            save_path: Path to save plot (displays if None)
        """
        df = self.create_comparison_table()
        
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        strategies = df['strategy'].values
        x = np.arange(len(strategies))
        width = 0.35
        
        axes[0, 0].bar(x, df['mean_profit'], width)
        axes[0, 0].set_ylabel('Mean Profit')
        axes[0, 0].set_title('Mean Terminal Profit')
        axes[0, 0].set_xticks(x)
        axes[0, 0].set_xticklabels(strategies, rotation=45, ha='right')
        axes[0, 0].grid(True, alpha=0.3)
        
        axes[0, 1].bar(x, df['std_profit'], width, color='orange')
        axes[0, 1].set_ylabel('Std Profit')
        axes[0, 1].set_title('Profit Standard Deviation')
        axes[0, 1].set_xticks(x)
        axes[0, 1].set_xticklabels(strategies, rotation=45, ha='right')
        axes[0, 1].grid(True, alpha=0.3)
        
        axes[1, 0].bar(x, df['mean_final_inventory'], width, color='green')
        axes[1, 0].set_ylabel('Mean Final Inventory')
        axes[1, 0].set_title('Mean Final Inventory')
        axes[1, 0].set_xticks(x)
        axes[1, 0].set_xticklabels(strategies, rotation=45, ha='right')
        axes[1, 0].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[1, 0].grid(True, alpha=0.3)
        
        axes[1, 1].bar(x, df['std_final_inventory'], width, color='red')
        axes[1, 1].set_ylabel('Std Final Inventory')
        axes[1, 1].set_title('Final Inventory Standard Deviation')
        axes[1, 1].set_xticks(x)
        axes[1, 1].set_xticklabels(strategies, rotation=45, ha='right')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
        else:
            plt.show()


class MultiExperimentAnalyzer:
    """Analyzer for multiple experiments across different gamma values."""
    
    def __init__(self, experiment_results: Dict[str, Dict[str, SimulationResult]]):
        """Initialize multi-experiment analyzer.
        
        Args:
            experiment_results: Dict mapping experiment names to their results
        """
        self.experiment_results = experiment_results
    
    def create_summary_table(self) -> pd.DataFrame:
        """Create comprehensive summary table across all experiments.
        
        Returns:
            DataFrame with all experiment results
        """
        data = []
        
        for exp_name, results in self.experiment_results.items():
            for strategy_name, result in results.items():
                summary = result.summary()
                summary['experiment'] = exp_name
                data.append(summary)
        
        df = pd.DataFrame(data)
        df = df[['experiment', 'strategy', 'mean_profit', 'std_profit', 
                 'mean_final_inventory', 'std_final_inventory', 'mean_trades', 'n_paths']]
        
        return df
    
    def plot_gamma_sensitivity(
        self, 
        gamma_values: List[float],
        save_path: Path | None = None
    ) -> None:
        """Plot how metrics vary with gamma.
        
        Args:
            gamma_values: List of gamma values used in experiments
            save_path: Path to save plot (displays if None)
        """
        df = self.create_summary_table()
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        for strategy in df['strategy'].unique():
            strategy_data = df[df['strategy'] == strategy]
            
            axes[0, 0].plot(gamma_values, strategy_data['mean_profit'], 
                           marker='o', label=strategy, linewidth=2)
            axes[0, 1].plot(gamma_values, strategy_data['std_profit'], 
                           marker='o', label=strategy, linewidth=2)
            axes[1, 0].plot(gamma_values, strategy_data['mean_final_inventory'], 
                           marker='o', label=strategy, linewidth=2)
            axes[1, 1].plot(gamma_values, strategy_data['std_final_inventory'], 
                           marker='o', label=strategy, linewidth=2)
        
        axes[0, 0].set_xlabel('Risk Aversion (γ)')
        axes[0, 0].set_ylabel('Mean Profit')
        axes[0, 0].set_title('Mean Terminal Profit vs Risk Aversion')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        axes[0, 1].set_xlabel('Risk Aversion (γ)')
        axes[0, 1].set_ylabel('Std Profit')
        axes[0, 1].set_title('Profit Std Dev vs Risk Aversion')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        axes[1, 0].set_xlabel('Risk Aversion (γ)')
        axes[1, 0].set_ylabel('Mean Final Inventory')
        axes[1, 0].set_title('Mean Final Inventory vs Risk Aversion')
        axes[1, 0].legend()
        axes[1, 0].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[1, 0].grid(True, alpha=0.3)
        
        axes[1, 1].set_xlabel('Risk Aversion (γ)')
        axes[1, 1].set_ylabel('Std Final Inventory')
        axes[1, 1].set_title('Final Inventory Std Dev vs Risk Aversion')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
        else:
            plt.show()
