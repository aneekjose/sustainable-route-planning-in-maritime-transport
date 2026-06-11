"""
Comparison Engine for Maritime Route Optimization Algorithms
============================================================
Unified framework to run all algorithms on identical test cases and collect metrics.

Features:
- Load test scenarios from JSON
- Execute GA, Dijkstra, A*, and PSO
- Collect comprehensive metrics
- Export results for analysis
"""

import json
import time
import sys
import os
from typing import Dict, List, Tuple
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fuel_model import get_vessel_params, evaluate_route, VESSEL_PRESETS
from ga_route_optimizer import run_ga
from algorithms.dijkstra_router import DijkstraRouter
from algorithms.astar_router import AStarRouter
from algorithms.pso_router import PSORouter


class ComparisonEngine:
    """
    Engine to compare multiple routing algorithms
    """
    
    def __init__(self, bbox: Tuple[float, float, float, float] = (20, 5, 60, 80)):
        """
        Initialize comparison engine
        
        Args:
            bbox: (north, south, west, east) bounding box for routing
        """
        self.bbox = bbox
        self.results = []
        
    def load_test_scenarios(self, filepath: str = "datasets/test_cases/route_scenarios.json") -> List[Dict]:
        """Load test scenarios from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return data["test_scenarios"]
    
    def run_baseline(self, scenario: Dict, vessel_params: Dict) -> Dict:
        """
        Run baseline (straight line) route
        """
        origin = (scenario["origin"]["latitude"], scenario["origin"]["longitude"])
        destination = (scenario["destination"]["latitude"], scenario["destination"]["longitude"])
        
        print(f"\n{'='*60}")
        print(f"BASELINE - {scenario['name']}")
        print(f"{'='*60}")
        
        start_time = time.time()
        result = evaluate_route(origin, [], destination, vessel_params)
        computation_time = time.time() - start_time
        
        return {
            "algorithm": "Baseline (Straight Line)",
            "scenario_id": scenario["id"],
            "scenario_name": scenario["name"],
            "success": True,
            "total_fuel_kg": result["total_fuel_kg"],
            "total_co2_kg": result["total_co2_kg"],
            "total_time_h": result["total_time_h"],
            "num_waypoints": 0,
            "computation_time_s": computation_time,
            "vessel_type": scenario["vessel_type"]
        }
    
    def run_genetic_algorithm(self, scenario: Dict, vessel_params: Dict) -> Dict:
        """
        Run Genetic Algorithm
        """
        origin = (scenario["origin"]["latitude"], scenario["origin"]["longitude"])
        destination = (scenario["destination"]["latitude"], scenario["destination"]["longitude"])
        
        print(f"\n{'='*60}")
        print(f"GENETIC ALGORITHM - {scenario['name']}")
        print(f"{'='*60}")
        
        try:
            # Run GA with reduced parameters for faster execution
            result = run_ga(
                origin, destination, vessel_params,
                waypoint_count=4,
                pop_size=40,  # Reduced for speed
                gens=100,     # Reduced for speed
                stop_save_pct=15.0
            )
            
            # Evaluate final route
            final_eval = result["best_eval"]
            
            return {
                "algorithm": "Genetic Algorithm",
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "success": True,
                "total_fuel_kg": final_eval["total_fuel_kg"],
                "total_co2_kg": final_eval["total_co2_kg"],
                "total_time_h": final_eval["total_time_h"],
                "num_waypoints": len(result["best_waypoints"]),
                "computation_time_s": result.get("computation_time", 0),
                "vessel_type": scenario["vessel_type"],
                "generations": len(result["history"]),
                "baseline_fuel_kg": result["baseline_eval"]["total_fuel_kg"],
                "fuel_savings_pct": 100 * (result["baseline_eval"]["total_fuel_kg"] - final_eval["total_fuel_kg"]) / result["baseline_eval"]["total_fuel_kg"]
            }
        except Exception as e:
            print(f"ERROR in GA: {e}")
            return {
                "algorithm": "Genetic Algorithm",
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "success": False,
                "error": str(e)
            }
    
    def run_dijkstra(self, scenario: Dict, vessel_params: Dict) -> Dict:
        """
        Run Dijkstra's Algorithm
        """
        origin = (scenario["origin"]["latitude"], scenario["origin"]["longitude"])
        destination = (scenario["destination"]["latitude"], scenario["destination"]["longitude"])
        
        print(f"\n{'='*60}")
        print(f"DIJKSTRA - {scenario['name']}")
        print(f"{'='*60}")
        
        try:
            router = DijkstraRouter(self.bbox, grid_resolution=0.15, vessel_params=vessel_params)
            result = router.find_route(origin, destination)
            
            if result["success"]:
                # Evaluate route for CO2 and time
                waypoints = result["waypoints"][1:-1]  # Exclude origin and destination
                eval_result = evaluate_route(origin, waypoints, destination, vessel_params)
                
                return {
                    "algorithm": "Dijkstra",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": True,
                    "total_fuel_kg": result["total_fuel_kg"],
                    "total_co2_kg": eval_result["total_co2_kg"],
                    "total_time_h": eval_result["total_time_h"],
                    "num_waypoints": result["num_waypoints"],
                    "computation_time_s": result["computation_time_s"],
                    "vessel_type": scenario["vessel_type"],
                    "nodes_expanded": result["nodes_expanded"],
                    "grid_resolution": result["grid_resolution"]
                }
            else:
                return {
                    "algorithm": "Dijkstra",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": False,
                    "error": result.get("error", "Unknown error")
                }
        except Exception as e:
            print(f"ERROR in Dijkstra: {e}")
            return {
                "algorithm": "Dijkstra",
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "success": False,
                "error": str(e)
            }
    
    def run_astar(self, scenario: Dict, vessel_params: Dict) -> Dict:
        """
        Run A* Algorithm
        """
        origin = (scenario["origin"]["latitude"], scenario["origin"]["longitude"])
        destination = (scenario["destination"]["latitude"], scenario["destination"]["longitude"])
        
        print(f"\n{'='*60}")
        print(f"A* ALGORITHM - {scenario['name']}")
        print(f"{'='*60}")
        
        try:
            router = AStarRouter(self.bbox, grid_resolution=0.15, vessel_params=vessel_params)
            result = router.find_route(origin, destination)
            
            if result["success"]:
                # Evaluate route for CO2 and time
                waypoints = result["waypoints"][1:-1]  # Exclude origin and destination
                eval_result = evaluate_route(origin, waypoints, destination, vessel_params)
                
                return {
                    "algorithm": "A*",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": True,
                    "total_fuel_kg": result["total_fuel_kg"],
                    "total_co2_kg": eval_result["total_co2_kg"],
                    "total_time_h": eval_result["total_time_h"],
                    "num_waypoints": result["num_waypoints"],
                    "computation_time_s": result["computation_time_s"],
                    "vessel_type": scenario["vessel_type"],
                    "nodes_expanded": result["nodes_expanded"],
                    "grid_resolution": result["grid_resolution"]
                }
            else:
                return {
                    "algorithm": "A*",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": False,
                    "error": result.get("error", "Unknown error")
                }
        except Exception as e:
            print(f"ERROR in A*: {e}")
            return {
                "algorithm": "A*",
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "success": False,
                "error": str(e)
            }
    
    def run_pso(self, scenario: Dict, vessel_params: Dict) -> Dict:
        """
        Run Particle Swarm Optimization
        """
        origin = (scenario["origin"]["latitude"], scenario["origin"]["longitude"])
        destination = (scenario["destination"]["latitude"], scenario["destination"]["longitude"])
        
        print(f"\n{'='*60}")
        print(f"PSO - {scenario['name']}")
        print(f"{'='*60}")
        
        try:
            router = PSORouter(
                self.bbox,
                num_waypoints=4,
                swarm_size=30,  # Reduced for speed
                max_iterations=50,  # Reduced for speed
                vessel_params=vessel_params
            )
            result = router.find_route(origin, destination)
            
            if result["success"]:
                # Evaluate route for CO2 and time
                eval_result = evaluate_route(origin, result["waypoints"], destination, vessel_params)
                
                return {
                    "algorithm": "PSO",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": True,
                    "total_fuel_kg": result["total_fuel_kg"],
                    "total_co2_kg": eval_result["total_co2_kg"],
                    "total_time_h": eval_result["total_time_h"],
                    "num_waypoints": result["num_waypoints"],
                    "computation_time_s": result["computation_time_s"],
                    "vessel_type": scenario["vessel_type"],
                    "iterations": result["iterations"],
                    "swarm_size": result["swarm_size"]
                }
            else:
                return {
                    "algorithm": "PSO",
                    "scenario_id": scenario["id"],
                    "scenario_name": scenario["name"],
                    "success": False,
                    "error": result.get("error", "Unknown error")
                }
        except Exception as e:
            print(f"ERROR in PSO: {e}")
            return {
                "algorithm": "PSO",
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "success": False,
                "error": str(e)
            }
    
    def run_comparison(self, scenario_ids: List[int] = None, algorithms: List[str] = None):
        """
        Run comparison on selected scenarios and algorithms
        
        Args:
            scenario_ids: List of scenario IDs to test (None = all)
            algorithms: List of algorithms to run (None = all)
        """
        # Load scenarios
        scenarios = self.load_test_scenarios()
        
        if scenario_ids:
            scenarios = [s for s in scenarios if s["id"] in scenario_ids]
        
        if not algorithms:
            algorithms = ["baseline", "ga", "dijkstra", "astar", "pso"]
        
        print(f"\n{'#'*60}")
        print(f"MARITIME ROUTE OPTIMIZATION - ALGORITHM COMPARISON")
        print(f"{'#'*60}")
        print(f"Scenarios: {len(scenarios)}")
        print(f"Algorithms: {', '.join(algorithms)}")
        print(f"{'#'*60}\n")
        
        # Run comparisons
        for scenario in scenarios:
            print(f"\n\n{'*'*60}")
            print(f"SCENARIO {scenario['id']}: {scenario['name']}")
            print(f"{'*'*60}")
            
            # Get vessel parameters
            vessel_type = scenario.get("vessel_type", "cargo")
            vessel_params = VESSEL_PRESETS.get(vessel_type, VESSEL_PRESETS["cargo"])
            print(f"Vessel type: {vessel_type}")
            print(f"Vessel params: {vessel_params}")
            
            # Run each algorithm
            if "baseline" in algorithms:
                result = self.run_baseline(scenario, vessel_params)
                self.results.append(result)
            
            if "ga" in algorithms:
                result = self.run_genetic_algorithm(scenario, vessel_params)
                self.results.append(result)
            
            if "dijkstra" in algorithms:
                result = self.run_dijkstra(scenario, vessel_params)
                self.results.append(result)
            
            if "astar" in algorithms:
                result = self.run_astar(scenario, vessel_params)
                self.results.append(result)
            
            if "pso" in algorithms:
                result = self.run_pso(scenario, vessel_params)
                self.results.append(result)
        
        # Save results
        self.save_results()
        self.generate_summary()
    
    def save_results(self):
        """Save results to JSON file"""
        output_file = f"results/raw_data/comparison_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "bbox": self.bbox,
                "results": self.results
            }, f, indent=2)
        
        print(f"\n[OK] Results saved: {output_file}")
    
    def generate_summary(self):
        """Generate summary table"""
        print(f"\n\n{'='*80}")
        print("COMPARISON SUMMARY")
        print(f"{'='*80}")
        
        # Group by scenario
        scenarios = {}
        for result in self.results:
            sid = result["scenario_id"]
            if sid not in scenarios:
                scenarios[sid] = {
                    "name": result["scenario_name"],
                    "results": []
                }
            scenarios[sid]["results"].append(result)
        
        # Print summary for each scenario
        for sid, data in sorted(scenarios.items()):
            print(f"\nScenario {sid}: {data['name']}")
            print("-" * 80)
            print(f"{'Algorithm':<20} {'Fuel (kg)':<15} {'Time (h)':<12} {'Waypoints':<12} {'Comp Time (s)':<15}")
            print("-" * 80)
            
            for result in data["results"]:
                if result["success"]:
                    algo = result["algorithm"]
                    fuel = result.get("total_fuel_kg", 0)
                    time_h = result.get("total_time_h", 0)
                    waypoints = result.get("num_waypoints", 0)
                    comp_time = result.get("computation_time_s", 0)
                    
                    print(f"{algo:<20} {fuel:<15.2f} {time_h:<12.2f} {waypoints:<12} {comp_time:<15.2f}")
                else:
                    print(f"{result['algorithm']:<20} FAILED: {result.get('error', 'Unknown')}")
        
        print(f"\n{'='*80}\n")


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Compare maritime routing algorithms")
    parser.add_argument("--scenarios", nargs="+", type=int, help="Scenario IDs to test (default: all)")
    parser.add_argument("--algorithms", nargs="+", choices=["baseline", "ga", "dijkstra", "astar", "pso"],
                       help="Algorithms to run (default: all)")
    parser.add_argument("--test-mode", action="store_true", help="Run single test scenario only")
    
    args = parser.parse_args()
    
    engine = ComparisonEngine()
    
    if args.test_mode:
        print("TEST MODE: Running scenario 1 with all algorithms")
        engine.run_comparison(scenario_ids=[1], algorithms=args.algorithms)
    else:
        engine.run_comparison(scenario_ids=args.scenarios, algorithms=args.algorithms)


if __name__ == "__main__":
    main()
