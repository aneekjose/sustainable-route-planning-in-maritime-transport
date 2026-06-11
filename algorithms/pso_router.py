"""
Particle Swarm Optimization for Maritime Route Optimization
===========================================================
PSO-based route optimization using swarm intelligence.

Approach:
- Particles represent candidate routes (waypoint sequences)
- Velocity updates based on personal best and global best
- Continuous optimization in waypoint space
"""

import numpy as np
import random
import math
import time
from typing import List, Tuple, Dict
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fuel_model import evaluate_route, get_vessel_params


class PSORouter:
    """
    Particle Swarm Optimization for maritime routing
    """
    
    def __init__(self, bbox: Tuple[float, float, float, float],
                 num_waypoints: int = 4,
                 swarm_size: int = 50,
                 max_iterations: int = 100,
                 vessel_params: Dict = None):
        """
        Initialize PSO router
        
        Args:
            bbox: (north, south, west, east) bounding box
            num_waypoints: Number of intermediate waypoints
            swarm_size: Number of particles in swarm
            max_iterations: Maximum iterations
            vessel_params: Vessel parameters for fuel calculation
        """
        self.north, self.south, self.west, self.east = bbox
        self.num_waypoints = num_waypoints
        self.swarm_size = swarm_size
        self.max_iterations = max_iterations
        self.vessel = vessel_params or get_vessel_params()
        
        # PSO parameters
        self.w = 0.7  # Inertia weight
        self.c1 = 1.5  # Cognitive coefficient
        self.c2 = 1.5  # Social coefficient
        
        # Adaptive inertia
        self.w_max = 0.9
        self.w_min = 0.4
        
        print(f"PSO Configuration:")
        print(f"  Swarm size: {self.swarm_size}")
        print(f"  Waypoints: {self.num_waypoints}")
        print(f"  Max iterations: {self.max_iterations}")
        print(f"  Inertia: {self.w}, Cognitive: {self.c1}, Social: {self.c2}")
    
    def _random_waypoint(self) -> Tuple[float, float]:
        """Generate random waypoint within bounding box"""
        lat = random.uniform(self.south, self.north)
        lon = random.uniform(self.west, self.east)
        return (lat, lon)
    
    def _clamp_waypoint(self, lat: float, lon: float) -> Tuple[float, float]:
        """Clamp waypoint to bounding box"""
        lat = max(self.south, min(self.north, lat))
        lon = max(self.west, min(self.east, lon))
        return (lat, lon)
    
    def _evaluate_particle(self, waypoints: List[Tuple[float, float]], 
                          origin: Tuple[float, float],
                          destination: Tuple[float, float]) -> float:
        """
        Evaluate fitness (fuel consumption) of a particle
        """
        try:
            result = evaluate_route(origin, waypoints, destination, self.vessel)
            fuel = result["total_fuel_kg"]
            
            if fuel is None or (isinstance(fuel, float) and math.isnan(fuel)):
                return float('inf')
            return float(fuel)
        except Exception as e:
            return float('inf')
    
    def find_route(self, origin: Tuple[float, float],
                   destination: Tuple[float, float]) -> Dict:
        """
        Find optimal route using PSO
        
        Args:
            origin: (lat, lon) starting point
            destination: (lat, lon) ending point
        
        Returns:
            Dictionary with route, fuel, and statistics
        """
        print(f"\nPSO: Finding route from {origin} to {destination}")
        start_time = time.time()
        
        # Initialize swarm
        particles = []  # List of waypoint lists
        velocities = []  # List of velocity vectors
        personal_best_positions = []
        personal_best_scores = []
        
        print("Initializing swarm...")
        for i in range(self.swarm_size):
            # Random particle
            particle = [self._random_waypoint() for _ in range(self.num_waypoints)]
            particles.append(particle)
            
            # Zero velocity initially
            velocity = [(0.0, 0.0) for _ in range(self.num_waypoints)]
            velocities.append(velocity)
            
            # Evaluate
            score = self._evaluate_particle(particle, origin, destination)
            personal_best_positions.append(particle.copy())
            personal_best_scores.append(score)
        
        # Find global best
        global_best_idx = np.argmin(personal_best_scores)
        global_best_position = personal_best_positions[global_best_idx].copy()
        global_best_score = personal_best_scores[global_best_idx]
        
        print(f"Initial best fuel: {global_best_score:.3f} kg")
        
        # PSO iterations
        history = [(0, global_best_score)]
        stagnation = 0
        
        for iteration in range(1, self.max_iterations + 1):
            # Adaptive inertia
            w = self.w_max - (self.w_max - self.w_min) * iteration / self.max_iterations
            
            improved = False
            
            for i in range(self.swarm_size):
                # Update velocity
                for j in range(self.num_waypoints):
                    # Current position and velocity
                    pos = particles[i][j]
                    vel = velocities[i][j]
                    
                    # Personal best
                    p_best = personal_best_positions[i][j]
                    
                    # Global best
                    g_best = global_best_position[j]
                    
                    # Velocity update
                    r1 = random.random()
                    r2 = random.random()
                    
                    new_vel_lat = (w * vel[0] + 
                                   self.c1 * r1 * (p_best[0] - pos[0]) +
                                   self.c2 * r2 * (g_best[0] - pos[0]))
                    
                    new_vel_lon = (w * vel[1] + 
                                   self.c1 * r1 * (p_best[1] - pos[1]) +
                                   self.c2 * r2 * (g_best[1] - pos[1]))
                    
                    velocities[i][j] = (new_vel_lat, new_vel_lon)
                    
                    # Position update
                    new_lat = pos[0] + new_vel_lat
                    new_lon = pos[1] + new_vel_lon
                    
                    # Clamp to bounds
                    particles[i][j] = self._clamp_waypoint(new_lat, new_lon)
                
                # Evaluate new position
                score = self._evaluate_particle(particles[i], origin, destination)
                
                # Update personal best
                if score < personal_best_scores[i]:
                    personal_best_scores[i] = score
                    personal_best_positions[i] = particles[i].copy()
                    
                    # Update global best
                    if score < global_best_score:
                        global_best_score = score
                        global_best_position = particles[i].copy()
                        improved = True
            
            history.append((iteration, global_best_score))
            
            if improved:
                stagnation = 0
                print(f"[Iter {iteration}] New best fuel: {global_best_score:.3f} kg")
            else:
                stagnation += 1
            
            # Early stopping
            if stagnation >= 20:
                print(f"No improvement for 20 iterations. Stopping at iteration {iteration}.")
                break
            
            # Progress
            if iteration % 10 == 0:
                print(f"[Iter {iteration}] Best fuel: {global_best_score:.3f} kg")
        
        computation_time = time.time() - start_time
        
        print(f"\nPSO Complete!")
        print(f"  Best fuel: {global_best_score:.3f} kg")
        print(f"  Iterations: {len(history) - 1}")
        print(f"  Computation time: {computation_time:.2f}s")
        
        return {
            "success": True,
            "algorithm": "PSO",
            "waypoints": global_best_position,
            "total_fuel_kg": global_best_score,
            "num_waypoints": len(global_best_position),
            "iterations": len(history) - 1,
            "computation_time_s": computation_time,
            "history": history,
            "swarm_size": self.swarm_size
        }


def main():
    """Test PSO router"""
    print("=" * 60)
    print("PSO MARITIME ROUTER")
    print("=" * 60)
    
    # Define bounding box
    bbox = (20, 5, 60, 80)  # Arabian Sea
    
    # Test route
    origin = (18.9388, 72.8354)  # Mumbai
    destination = (15.2993, 74.1240)  # Goa
    
    # Create router
    router = PSORouter(bbox, num_waypoints=4, swarm_size=30, max_iterations=50)
    
    # Find route
    result = router.find_route(origin, destination)
    
    if result["success"]:
        print("\n" + "=" * 60)
        print("ROUTE FOUND")
        print("=" * 60)
        print(f"Total Fuel: {result['total_fuel_kg']:.3f} kg")
        print(f"Waypoints: {result['num_waypoints']}")
        print(f"Iterations: {result['iterations']}")
        print(f"Computation Time: {result['computation_time_s']:.2f}s")
        print("\nWaypoints:")
        for i, wp in enumerate(result['waypoints']):
            print(f"  {i+1}. ({wp[0]:.4f}, {wp[1]:.4f})")
    else:
        print(f"\nERROR: {result.get('error', 'Unknown error')}")


if __name__ == "__main__":
    main()
