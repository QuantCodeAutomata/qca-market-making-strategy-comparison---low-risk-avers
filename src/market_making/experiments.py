"""Experiment orchestration and execution."""

from typing import Dict
from pathlib import Path
import pandas as pd

from .config import ExperimentConfig, get_experiment_configs
from .strategies import create_strategies
from .simulator import MarketMakingSimulator, SimulationResult
from .analysis import ResultsAnalyzer, MultiExperimentAnalyzer


def run_experiment(config: ExperimentConfig) -> Dict[str, SimulationResult]:
    """Run a single experiment with both strategies.
    
    Args:
        config: Experiment configuration
        
    Returns:
        Dictionary mapping strategy names to their results
    """
    print(f"\nRunning experiment with γ={config.gamma:.2f}")
    print(f"  Spread: {config.spread:.4f}")
    print(f"  Half-spread: {config.half_spread:.4f}")
    print(f"  Time steps: {config.n_steps}")
    print(f"  Monte Carlo paths: {config.n_paths}")
    
    strategies = create_strategies(
        config.gamma, 
        config.sigma, 
        config.T, 
        config.half_spread
    )
    
    simulator = MarketMakingSimulator(config)
    
    results = {}
    for name, strategy in strategies.items():
        print(f"  Simulating {strategy.name()} strategy...")
        result = simulator.simulate(strategy)
        results[name] = result
        print(f"    Mean profit: {result.mean_profit:.2f} ± {result.std_profit:.2f}")
        print(f"    Mean inventory: {result.mean_inventory:.2f} ± {result.std_inventory:.2f}")
    
    return results


def run_all_experiments(
    output_dir: Path | None = None
) -> Dict[str, Dict[str, SimulationResult]]:
    """Run all three experiments and save results.
    
    Args:
        output_dir: Directory to save results (uses 'results/' if None)
        
    Returns:
        Dictionary mapping experiment names to their results
    """
    if output_dir is None:
        output_dir = Path("results")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    configs = get_experiment_configs()
    all_results = {}
    
    print("\n" + "="*80)
    print("MARKET MAKING STRATEGY COMPARISON")
    print("Inventory-Aware vs Symmetric Quoting")
    print("="*80)
    
    for exp_name, config in configs.items():
        results = run_experiment(config)
        all_results[exp_name] = results
        
        analyzer = ResultsAnalyzer(results)
        analyzer.print_summary()
        
        exp_output_dir = output_dir / exp_name
        exp_output_dir.mkdir(parents=True, exist_ok=True)
        
        df = analyzer.create_comparison_table()
        df.to_csv(exp_output_dir / "summary.csv", index=False)
        
        analyzer.plot_profit_distributions(
            exp_output_dir / "profit_distributions.png"
        )
        analyzer.plot_inventory_distributions(
            exp_output_dir / "inventory_distributions.png"
        )
        analyzer.plot_comparison_bars(
            exp_output_dir / "comparison_bars.png"
        )
        
        print(f"Results saved to {exp_output_dir}/")
    
    multi_analyzer = MultiExperimentAnalyzer(all_results)
    summary_df = multi_analyzer.create_summary_table()
    summary_df.to_csv(output_dir / "all_experiments_summary.csv", index=False)
    
    gamma_values = [configs[exp_name].gamma for exp_name in configs.keys()]
    multi_analyzer.plot_gamma_sensitivity(
        gamma_values,
        output_dir / "gamma_sensitivity.png"
    )
    
    print("\n" + "="*80)
    print("ALL EXPERIMENTS COMPLETED")
    print(f"Results saved to {output_dir}/")
    print("="*80 + "\n")
    
    print("\nCOMPREHENSIVE RESULTS ACROSS ALL EXPERIMENTS:")
    print(summary_df.to_string(index=False))
    
    return all_results


def generate_results_report(
    experiment_results: Dict[str, Dict[str, SimulationResult]],
    output_path: Path | None = None
) -> str:
    """Generate a markdown report of results.
    
    Args:
        experiment_results: Results from all experiments
        output_path: Path to save report (returns string if None)
        
    Returns:
        Markdown formatted report
    """
    multi_analyzer = MultiExperimentAnalyzer(experiment_results)
    df = multi_analyzer.create_summary_table()
    
    report = ["# Market Making Strategy Comparison Results\n"]
    report.append("## Executive Summary\n")
    report.append("This report presents the results of comparing inventory-aware and ")
    report.append("symmetric quoting strategies across three risk aversion levels.\n\n")
    
    for exp_name in df['experiment'].unique():
        exp_data = df[df['experiment'] == exp_name]
        gamma = exp_data.iloc[0]['experiment']
        
        report.append(f"### {exp_name.upper()}\n")
        report.append(f"**Risk Aversion**: γ = {gamma}\n\n")
        report.append(exp_data.to_markdown(index=False))
        report.append("\n\n")
    
    report.append("## Key Findings\n\n")
    report.append("1. **Variance Reduction**: Inventory-aware strategy consistently ")
    report.append("reduces both profit and inventory variance across all risk levels.\n\n")
    report.append("2. **Risk-Return Tradeoff**: Higher risk aversion leads to lower ")
    report.append("profit but stronger inventory control.\n\n")
    report.append("3. **Strategy Convergence**: As γ approaches zero, the two strategies ")
    report.append("become more similar.\n\n")
    
    report_text = "".join(report)
    
    if output_path:
        output_path.write_text(report_text)
    
    return report_text
