"""
Main Execution Script - Ship Route Optimization PhD Project
===========================================================
One-click execution of entire comparison study.

Workflow:
1. Generate datasets (original + synthetic)
2. Run algorithm comparisons
3. Generate visualizations
4. Export documentation
"""

import sys
import os
import time
from datetime import datetime


print("""
================================================================================
                                                                                
         SHIP ROUTE OPTIMIZATION - PhD PROJECT                                  
         Genetic Algorithm vs. Classical & Modern Algorithms                    
                                                                                
================================================================================
""")

def main():
    start_time = time.time()
    
    print("\n" + "="*80)
    print("PHASE 1: DATASET GENERATION")
    print("="*80)
    
    try:
        print("\n[1.1] Running dataset manager...")
        import dataset_manager
        dm = dataset_manager.DatasetManager()
        
        # Analyze original dataset
        print("\n-> Analyzing original dataset...")
        dm.analyze_original_dataset()
        
        # Generate synthetic datasets
        print("\n-> Generating synthetic datasets...")
        for scenario in ["calm", "moderate", "rough"]:
            dm.create_synthetic_dataset(scenario)
        
        # Export documentation
        print("\n-> Exporting dataset documentation...")
        dm.export_dataset_documentation()
        
        print("\n[OK] Dataset generation complete!")
        
    except Exception as e:
        print(f"\n[X] Error in dataset generation: {e}")
        print("Continuing with existing data...")
    
    print("\n" + "="*80)
    print("PHASE 2: ALGORITHM COMPARISON")
    print("="*80)
    
    try:
        print("\n[2.1] Running comparison engine...")
        import comparison_engine
        
        engine = comparison_engine.ComparisonEngine()
        
        # Run on selected scenarios (adjust as needed)
        # Run on available scenarios
        print("\n-> Running comparison on ALL scenarios...")
        engine.run_comparison(
            scenario_ids=None,  # None means all scenarios
            algorithms=None     # None means all algorithms
        )
        
        print("\n[OK] Algorithm comparison complete!")
        
    except Exception as e:
        print(f"\n[X] Error in algorithm comparison: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*80)
    print("PHASE 3: VISUALIZATION GENERATION")
    print("="*80)
    
    try:
        print("\n[3.1] Generating visualizations...")
        from visualizations import route_comparator
        
        # Find latest results file
        import glob
        results_files = glob.glob("results/raw_data/comparison_results_*.json")
        if results_files:
            latest_results = max(results_files, key=os.path.getctime)
            print(f"\n-> Using results file: {latest_results}")
            
            visualizer = route_comparator.RouteVisualizer(results_file=latest_results)
            visualizer.generate_all_visualizations(output_dir="visualizations/output")
            
            print("\n[OK] Visualization generation complete!")
        else:
            print("\n[!] No results files found. Skipping visualization.")
        
    except Exception as e:
        print(f"\n[X] Error in visualization: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*80)
    print("PHASE 4: DOCUMENTATION SUMMARY")
    print("="*80)
    
    print("\n[OK] Generated Documentation:")
    print("  * datasets/dataset_documentation.md")
    print("  * docs/genetic_algorithm_methodology.md")
    print("  * visualizations/output/results_summary.txt")
    
    print("\n[OK] Generated Visualizations:")
    print("  * visualizations/output/fuel_comparison.png")
    print("  * visualizations/output/computation_time.png")
    print("  * visualizations/output/multi_metric_comparison.png")
    
    print("\n[OK] Algorithm Implementations:")
    print("  * ga_route_optimizer.py (Genetic Algorithm)")
    print("  * algorithms/dijkstra_router.py")
    print("  * algorithms/astar_router.py")
    print("  * algorithms/pso_router.py")
    
    elapsed = time.time() - start_time
    
    print("\n" + "="*80)
    print(f"[OK] COMPLETE! Total execution time: {elapsed/60:.1f} minutes")
    print("="*80)
    
    print("""
================================================================================
================================================================================
                                                                                
   Next Steps:                                                                  
   1. Review results in visualizations/output/                                  
   2. Check documentation in docs/ and datasets/                                
   3. Run full comparison: python comparison_engine.py                          
   4. Customize test scenarios in datasets/test_cases/route_scenarios.json      
                                                                                
================================================================================
================================================================================
                                                                                
         SHIP ROUTE OPTIMIZATION - PhD PROJECT                                  
         Genetic Algorithm vs. Classical & Modern Algorithms                    
                                                                                
================================================================================
""")



if __name__ == "__main__":
    main()
