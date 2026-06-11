"""
Dijkstra's Algorithm for Maritime Route Optimization
====================================================
Grid-based shortest path algorithm adapted for fuel-efficient ship routing.

Approach:
- Discretize ocean region into grid graph
- Edge weights = fuel consumption between grid cells
- Find minimum fuel path using Dijkstra's algorithm
"""

import numpy as np
import heapq
import math
import time
from typing import List, Tuple, Dict, Optional
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fuel_model import fuel_for_segment, get_vessel_params


class DijkstraRouter:
    """
    Dijkstra's algorithm for maritime routing
    """
    
    def __init__(self, bbox: Tuple[float, float, float, float], 
                 grid_resolution: float = 0.1, vessel_params: Dict = None):
        """
        Initialize Dijkstra router
        
        Args:
            bbox: (north, south, west, east) bounding box
            grid_resolution: Grid cell size in degrees (default 0.1° ~ 11km)
            vessel_params: Vessel parameters for fuel calculation
        """
        self.north, self.south, self.west, self.east = bbox
        self.resolution = grid_resolution
        self.vessel = vessel_params or get_vessel_params()
        
        # Create grid
        self.lats = np.arange(self.south, self.north + self.resolution, self.resolution)
        self.lons = np.arange(self.west, self.east + self.resolution, self.resolution)
        
        self.grid_height = len(self.lats)
        self.grid_width = len(self.lons)
        
        print(f"Dijkstra Grid: {self.grid_height} x {self.grid_width} = {self.grid_height * self.grid_width} nodes")
    
    def _latlon_to_grid(self, lat: float, lon: float) -> Tuple[int, int]:
        """Convert lat/lon to grid indices"""
        i = int((lat - self.south) / self.resolution)
        j = int((lon - self.west) / self.resolution)
        i = max(0, min(i, self.grid_height - 1))
        j = max(0, min(j, self.grid_width - 1))
        return (i, j)
    
    def _grid_to_latlon(self, i: int, j: int) -> Tuple[float, float]:
        """Convert grid indices to lat/lon"""
        lat = self.south + i * self.resolution
        lon = self.west + j * self.resolution
        return (lat, lon)
    
    def _get_neighbors(self, i: int, j: int) -> List[Tuple[int, int]]:
        """Get valid neighboring grid cells (8-connected)"""
        neighbors = []
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if 0 <= ni < self.grid_height and 0 <= nj < self.grid_width:
                    neighbors.append((ni, nj))
        return neighbors
    
    def _edge_cost(self, from_cell: Tuple[int, int], to_cell: Tuple[int, int]) -> float:
        """
        Calculate fuel cost to move from one grid cell to another
        """
        lat1, lon1 = self._grid_to_latlon(*from_cell)
        lat2, lon2 = self._grid_to_latlon(*to_cell)
        
        try:
            seg = fuel_for_segment(lat1, lon1, lat2, lon2, self.vessel)
            fuel = seg["fuel_kg"]
            
            if fuel is None or (isinstance(fuel, float) and math.isnan(fuel)):
                return float('inf')
            return float(fuel)
        except Exception as e:
            # If fuel calculation fails, use distance-based estimate
            return float('inf')
    
    def find_route(self, origin: Tuple[float, float], 
                   destination: Tuple[float, float]) -> Dict:
        """
        Find optimal route using Dijkstra's algorithm
        
        Args:
            origin: (lat, lon) starting point
            destination: (lat, lon) ending point
        
        Returns:
            Dictionary with route, fuel, and statistics
        """
        print(f"\nDijkstra: Finding route from {origin} to {destination}")
        start_time = time.time()
        
        # Convert to grid coordinates
        start_cell = self._latlon_to_grid(*origin)
        goal_cell = self._latlon_to_grid(*destination)
        
        print(f"Start cell: {start_cell}, Goal cell: {goal_cell}")
        
        # Initialize
        dist = {}  # Best distance to each cell
        prev = {}  # Previous cell in optimal path
        dist[start_cell] = 0
        
        # Priority queue: (distance, cell)
        pq = [(0, start_cell)]
        visited = set()
        nodes_expanded = 0
        
        while pq:
            current_dist, current_cell = heapq.heappop(pq)
            
            if current_cell in visited:
                continue
            
            visited.add(current_cell)
            nodes_expanded += 1
            
            # Progress indicator
            if nodes_expanded % 100 == 0:
                print(f"  Expanded {nodes_expanded} nodes...", end='\r')
            
            # Goal reached
            if current_cell == goal_cell:
                print(f"\n  Goal reached! Nodes expanded: {nodes_expanded}")
                break
            
            # Explore neighbors
            for neighbor in self._get_neighbors(*current_cell):
                if neighbor in visited:
                    continue
                
                edge_cost = self._edge_cost(current_cell, neighbor)
                if edge_cost == float('inf'):
                    continue
                
                new_dist = current_dist + edge_cost
                
                if neighbor not in dist or new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    prev[neighbor] = current_cell
                    heapq.heappush(pq, (new_dist, neighbor))
        
        # Reconstruct path
        if goal_cell not in prev and goal_cell != start_cell:
            print("  ERROR: No path found!")
            return {
                "success": False,
                "error": "No path found",
                "nodes_expanded": nodes_expanded,
                "computation_time": time.time() - start_time
            }
        
        # Build path
        path_cells = []
        current = goal_cell
        while current in prev:
            path_cells.append(current)
            current = prev[current]
        path_cells.append(start_cell)
        path_cells.reverse()
        
        # Convert to lat/lon waypoints
        waypoints = [self._grid_to_latlon(i, j) for i, j in path_cells]
        
        # Calculate total fuel
        total_fuel = dist.get(goal_cell, 0)
        
        computation_time = time.time() - start_time
        
        print(f"  Total fuel: {total_fuel:.3f} kg")
        print(f"  Waypoints: {len(waypoints)}")
        print(f"  Computation time: {computation_time:.2f}s")
        
        return {
            "success": True,
            "algorithm": "Dijkstra",
            "waypoints": waypoints,
            "total_fuel_kg": total_fuel,
            "num_waypoints": len(waypoints),
            "nodes_expanded": nodes_expanded,
            "computation_time_s": computation_time,
            "grid_resolution": self.resolution
        }


def main():
    """Test Dijkstra router"""
    print("=" * 60)
    print("DIJKSTRA MARITIME ROUTER")
    print("=" * 60)
    
    # Define bounding box
    bbox = (20, 5, 60, 80)  # Arabian Sea
    
    # Test route
    origin = (18.9388, 72.8354)  # Mumbai
    destination = (15.2993, 74.1240)  # Goa
    
    # Create router
    router = DijkstraRouter(bbox, grid_resolution=0.2)  # 0.2° for faster testing
    
    # Find route
    result = router.find_route(origin, destination)
    
    if result["success"]:
        print("\n" + "=" * 60)
        print("ROUTE FOUND")
        print("=" * 60)
        print(f"Total Fuel: {result['total_fuel_kg']:.3f} kg")
        print(f"Waypoints: {result['num_waypoints']}")
        print(f"Nodes Expanded: {result['nodes_expanded']}")
        print(f"Computation Time: {result['computation_time_s']:.2f}s")
        print("\nFirst 5 waypoints:")
        for i, wp in enumerate(result['waypoints'][:5]):
            print(f"  {i+1}. ({wp[0]:.4f}, {wp[1]:.4f})")
    else:
        print(f"\nERROR: {result.get('error', 'Unknown error')}")


if __name__ == "__main__":
    main()
