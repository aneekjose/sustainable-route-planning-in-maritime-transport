"""
Route Comparison Visualizer
===========================
Generate comprehensive visualizations for algorithm comparison.

Features:
- Interactive route maps with all algorithms
- Fuel efficiency comparison charts
- Convergence plots
- Multi-metric radar charts
- Publication-quality figures
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import json
import folium
from folium import plugins
import os
from typing import List, Dict
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class RouteVisualizer:
    """
    Comprehensive visualization suite for route comparison
    """
    
    def __init__(self, results_file: str = None):
        """
        Initialize visualizer
        
        Args:
            results_file: Path to comparison results JSON
        """
        self.results = []
        if results_file and os.path.exists(results_file):
            self.load_results(results_file)
        
        # Color scheme for algorithms
        self.colors = {
            "Baseline (Straight Line)": "#808080",
            "Genetic Algorithm": "#FF6B6B",
            "Dijkstra": "#4ECDC4",
            "A*": "#45B7D1",
            "PSO": "#FFA07A"
        }
        
        # Set publication style
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except:
            plt.style.use('seaborn-darkgrid')
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['font.size'] = 11
        plt.rcParams['axes.labelsize'] = 12
        plt.rcParams['axes.titlesize'] = 14
        plt.rcParams['legend.fontsize'] = 10
    
    def load_results(self, filepath: str):
        """Load results from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
            self.results = data.get("results", [])
        print(f"Loaded {len(self.results)} results from {filepath}")
    
    def create_fuel_comparison_chart(self, scenario_id: int = None, output_file: str = "fuel_comparison.png"):
        """
        Create bar chart comparing fuel consumption across algorithms
        """
        # Filter results
        if scenario_id:
            data = [r for r in self.results if r.get("scenario_id") == scenario_id and r.get("success")]
        else:
            data = [r for r in self.results if r.get("success")]
        
        if not data:
            print("No data to visualize")
            return
        
        # Group by algorithm
        algo_fuel = {}
        for result in data:
            algo = result["algorithm"]
            fuel = result.get("total_fuel_kg", 0)
            if algo not in algo_fuel:
                algo_fuel[algo] = []
            algo_fuel[algo].append(fuel)
        
        # Calculate means
        algorithms = list(algo_fuel.keys())
        mean_fuels = [np.mean(algo_fuel[algo]) for algo in algorithms]
        std_fuels = [np.std(algo_fuel[algo]) if len(algo_fuel[algo]) > 1 else 0 for algo in algorithms]
        
        # Create plot
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(algorithms))
        bars = ax.bar(x, mean_fuels, yerr=std_fuels, capsize=5,
                      color=[self.colors.get(algo, "#999999") for algo in algorithms],
                      edgecolor='black', linewidth=1.5, alpha=0.8)
        
        # Add value labels on bars
        for i, (bar, fuel) in enumerate(zip(bars, mean_fuels)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{fuel:.1f} kg',
                   ha='center', va='bottom', fontweight='bold', fontsize=10)
            
            # Add percentage improvement vs baseline
            if algorithms[i] != "Baseline (Straight Line)" and "Baseline (Straight Line)" in algo_fuel:
                baseline = np.mean(algo_fuel["Baseline (Straight Line)"])
                improvement = 100 * (baseline - fuel) / baseline
                ax.text(bar.get_x() + bar.get_width()/2., height * 0.5,
                       f'{improvement:+.1f}%',
                       ha='center', va='center', fontsize=9,
                       color='white', fontweight='bold',
                       bbox=dict(boxstyle='round', facecolor='black', alpha=0.7))
        
        ax.set_xlabel('Algorithm', fontweight='bold')
        ax.set_ylabel('Total Fuel Consumption (kg)', fontweight='bold')
        ax.set_title('Fuel Efficiency Comparison Across Algorithms', fontweight='bold', fontsize=16)
        ax.set_xticks(x)
        ax.set_xticklabels(algorithms, rotation=15, ha='right')
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"[OK] Saved: {output_file}")
        plt.close()
    
    def create_computation_time_chart(self, scenario_id: int = None, output_file: str = "computation_time.png"):
        """
        Create chart comparing computational efficiency
        """
        # Filter results
        if scenario_id:
            data = [r for r in self.results if r.get("scenario_id") == scenario_id and r.get("success")]
        else:
            data = [r for r in self.results if r.get("success")]
        
        if not data:
            print("No data to visualize")
            return
        
        # Group by algorithm
        algo_time = {}
        for result in data:
            algo = result["algorithm"]
            time_s = result.get("computation_time_s", 0)
            if algo not in algo_time:
                algo_time[algo] = []
            algo_time[algo].append(time_s)
        
        # Calculate means
        algorithms = list(algo_time.keys())
        mean_times = [np.mean(algo_time[algo]) for algo in algorithms]
        
        # Create plot
        fig, ax = plt.subplots(figsize=(12, 7))

        # Handle zero values for log scale
        min_val = min([v for v in mean_times if v > 0] or [0.001])
        plot_times = [max(v, min_val * 0.1) for v in mean_times]
        
        x = np.arange(len(algorithms))
        bars = ax.bar(x, plot_times,
                      color=[self.colors.get(algo, "#999999") for algo in algorithms],
                      edgecolor='black', linewidth=1.5, alpha=0.8)
        
        # Add value labels
        for bar, time_val in zip(bars, mean_times):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{time_val:.2f}s',
                   ha='center', va='bottom', fontweight='bold')
        
        ax.set_xlabel('Algorithm', fontweight='bold')
        ax.set_ylabel('Computation Time (seconds)', fontweight='bold')
        ax.set_title('Computational Efficiency Comparison', fontweight='bold', fontsize=16)
        ax.set_xticks(x)
        ax.set_xticklabels(algorithms, rotation=15, ha='right')
        ax.set_yscale('log')  # Log scale for better visualization
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"[OK] Saved: {output_file}")
        plt.close()
    
    def create_multi_metric_comparison(self, scenario_id: int = None, output_file: str = "multi_metric_comparison.png"):
        """
        Create grouped bar chart with multiple metrics
        """
        # Filter results
        if scenario_id:
            data = [r for r in self.results if r.get("scenario_id") == scenario_id and r.get("success")]
        else:
            data = [r for r in self.results if r.get("success")]
        
        if not data:
            print("No data to visualize")
            return
        
        # Group by algorithm
        algo_data = {}
        for result in data:
            algo = result["algorithm"]
            if algo not in algo_data:
                algo_data[algo] = {"fuel": [], "time": [], "waypoints": []}
            algo_data[algo]["fuel"].append(result.get("total_fuel_kg", 0))
            algo_data[algo]["time"].append(result.get("total_time_h", 0))
            algo_data[algo]["waypoints"].append(result.get("num_waypoints", 0))
        
        algorithms = list(algo_data.keys())
        
        # Normalize metrics to 0-100 scale for comparison
        fuel_vals = [np.mean(algo_data[algo]["fuel"]) for algo in algorithms]
        time_vals = [np.mean(algo_data[algo]["time"]) for algo in algorithms]
        wp_vals = [np.mean(algo_data[algo]["waypoints"]) for algo in algorithms]
        
        # Create figure with subplots
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        x = np.arange(len(algorithms))
        width = 0.6
        
        # Fuel subplot
        axes[0].bar(x, fuel_vals, width, color=[self.colors.get(algo, "#999999") for algo in algorithms],
                   edgecolor='black', linewidth=1.5, alpha=0.8)
        axes[0].set_ylabel('Fuel (kg)', fontweight='bold')
        axes[0].set_title('Fuel Consumption', fontweight='bold')
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(algorithms, rotation=15, ha='right')
        axes[0].grid(axis='y', alpha=0.3)
        
        # Time subplot
        axes[1].bar(x, time_vals, width, color=[self.colors.get(algo, "#999999") for algo in algorithms],
                   edgecolor='black', linewidth=1.5, alpha=0.8)
        axes[1].set_ylabel('Travel Time (hours)', fontweight='bold')
        axes[1].set_title('Travel Time', fontweight='bold')
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(algorithms, rotation=15, ha='right')
        axes[1].grid(axis='y', alpha=0.3)
        
        # Waypoints subplot
        axes[2].bar(x, wp_vals, width, color=[self.colors.get(algo, "#999999") for algo in algorithms],
                   edgecolor='black', linewidth=1.5, alpha=0.8)
        axes[2].set_ylabel('Number of Waypoints', fontweight='bold')
        axes[2].set_title('Route Complexity', fontweight='bold')
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(algorithms, rotation=15, ha='right')
        axes[2].grid(axis='y', alpha=0.3)
        
        plt.suptitle('Multi-Metric Algorithm Comparison', fontweight='bold', fontsize=18, y=1.02)
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"[OK] Saved: {output_file}")
        plt.close()
    
    def create_summary_table(self, output_file: str = "results_summary.txt"):
        """
        Create text summary table of results
        """
        # Group by scenario
        scenarios = {}
        for result in self.results:
            if not result.get("success"):
                continue
            sid = result["scenario_id"]
            if sid not in scenarios:
                scenarios[sid] = {
                    "name": result["scenario_name"],
                    "results": []
                }
            scenarios[sid]["results"].append(result)
        
        # Generate table
        output = []
        output.append("=" * 100)
        output.append("MARITIME ROUTE OPTIMIZATION - RESULTS SUMMARY")
        output.append("=" * 100)
        output.append("")
        
        for sid, data in sorted(scenarios.items()):
            output.append(f"\nScenario {sid}: {data['name']}")
            output.append("-" * 100)
            output.append(f"{'Algorithm':<25} {'Fuel (kg)':<15} {'CO2 (kg)':<15} {'Time (h)':<12} {'Waypoints':<12} {'Comp Time (s)':<15}")
            output.append("-" * 100)
            
            for result in data["results"]:
                algo = result["algorithm"]
                fuel = result.get("total_fuel_kg", 0)
                co2 = result.get("total_co2_kg", 0)
                time_h = result.get("total_time_h", 0)
                waypoints = result.get("num_waypoints", 0)
                comp_time = result.get("computation_time_s", 0)
                
                output.append(f"{algo:<25} {fuel:<15.2f} {co2:<15.2f} {time_h:<12.2f} {waypoints:<12} {comp_time:<15.2f}")
            
            output.append("")
        
        output.append("=" * 100)
        
        # Save to file
        with open(output_file, 'w') as f:
            f.write('\n'.join(output))
        
        print(f"[OK] Saved: {output_file}")
        
        # Also print to console
        print('\n'.join(output))
    
    def generate_all_visualizations(self, output_dir: str = "visualizations"):
        """
        Generate all visualization types
        """
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n" + "=" * 60)
        print("GENERATING VISUALIZATIONS")
        print("=" * 60)
        
        # Fuel comparison
        print("\n[1/4] Creating fuel comparison chart...")
        self.create_fuel_comparison_chart(output_file=f"{output_dir}/fuel_comparison.png")
        
        # Computation time
        print("\n[2/4] Creating computation time chart...")
        self.create_computation_time_chart(output_file=f"{output_dir}/computation_time.png")
        
        # Multi-metric
        print("\n[3/4] Creating multi-metric comparison...")
        self.create_multi_metric_comparison(output_file=f"{output_dir}/multi_metric_comparison.png")
        
        # Summary table
        print("\n[4/4] Creating summary table...")
        self.create_summary_table(output_file=f"{output_dir}/results_summary.txt")
        
        print("\n" + "=" * 60)
        print(f"[OK] All visualizations saved to: {output_dir}/")
        print("=" * 60)


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate route comparison visualizations")
    parser.add_argument("--results", type=str, help="Path to results JSON file")
    parser.add_argument("--output-dir", type=str, default="visualizations", help="Output directory")
    
    args = parser.parse_args()
    
    visualizer = RouteVisualizer(results_file=args.results)
    visualizer.generate_all_visualizations(output_dir=args.output_dir)


if __name__ == "__main__":
    main()
