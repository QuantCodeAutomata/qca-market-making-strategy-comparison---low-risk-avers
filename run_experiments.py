#!/usr/bin/env python3
"""Main script to run all market making experiments."""

from pathlib import Path
from src.market_making.experiments import run_all_experiments, generate_results_report


def main() -> None:
    """Run all experiments and generate reports."""
    output_dir = Path("results")
    
    print("Starting market making strategy comparison experiments...")
    
    experiment_results = run_all_experiments(output_dir)
    
    report = generate_results_report(
        experiment_results,
        output_dir / "RESULTS_REPORT.md"
    )
    
    print(f"\nResults report saved to {output_dir / 'RESULTS_REPORT.md'}")
    
    print("\nExperiment completed successfully!")


if __name__ == "__main__":
    main()
