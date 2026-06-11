# Ship Route Optimization - PhD Project

[![Python 3.6+](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Genetic Algorithm-Based Maritime Route Optimization with Multi-Algorithm Comparison**

This PhD research project implements and compares multiple optimization algorithms for fuel-efficient ship routing, with a focus on Genetic Algorithms. The system integrates real oceanographic data (ERA5 wind/wave, HYCOM currents) to find optimal routes that minimize fuel consumption while considering environmental conditions.

---

## 🎯 Key Features

- **4 Routing Algorithms**: Genetic Algorithm, Dijkstra, A*, Particle Swarm Optimization
- **Real Environmental Data**: ERA5 Reanalysis + HYCOM Ocean Model
- **Synthetic Dataset Generation**: Statistical modeling for controlled experiments
- **Comprehensive Comparison**: Fuel efficiency, computation time, route quality
- **Publication-Ready Visualizations**: Charts, graphs, and interactive maps
- **Detailed Documentation**: PhD-quality methodology and analysis

---

## 📊 Quick Results Preview

**Expected Fuel Savings** (vs. straight-line baseline):
- Genetic Algorithm: **15-25%**
- Dijkstra/A*: **15-25%** (optimal for discretized space)
- PSO: **10-20%**

---

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.6+ with packages:
pip install numpy xarray matplotlib folium scipy netCDF4
```

### Run Complete Analysis

```bash
# One-command execution: datasets + comparison + visualizations
python run_full_comparison.py
```

### Run Individual Algorithms

```bash
# Genetic Algorithm
python ga_route_optimizer.py

# Dijkstra
python algorithms/dijkstra_router.py

# A*
python algorithms/astar_router.py

# PSO
python algorithms/pso_router.py
```

### Run Full Comparison

```bash
# Compare all algorithms on all test scenarios
python comparison_engine.py

# Compare specific algorithms
python comparison_engine.py --algorithms ga pso

# Test mode (single scenario)
python comparison_engine.py --test-mode
```

---

## 📁 Project Structure

```
ship1 - Copy/
├── 📂 Data/                       # Original ERA5 & HYCOM data (3.6GB)
├── 📂 datasets/
│   ├── original/                  # Original dataset docs & statistics
│   ├── synthetic/                 # Generated synthetic scenarios
│   ├── test_cases/                # Predefined test routes
│   └── dataset_documentation.md   # Comprehensive dataset guide
├── 📂 algorithms/
│   ├── dijkstra_router.py         # Dijkstra implementation
│   ├── astar_router.py            # A* implementation
│   └── pso_router.py              # PSO implementation
├── 📂 visualizations/
│   ├── route_comparator.py        # Visualization generator
│   └── output/                    # Generated charts
├── 📂 docs/
│   ├── genetic_algorithm_methodology.md  # Detailed GA explanation
│   └── project_documentation.md          # Complete project docs
├── 📂 results/
│   ├── raw_data/                  # JSON comparison results
│   ├── comparison_tables/         # CSV tables
│   └── statistical_analysis/      # Statistical tests
├── 🐍 ga_route_optimizer.py       # Genetic Algorithm (main)
├── 🐍 fuel_model.py               # Fuel consumption model
├── 🐍 preprocess.py               # Environmental data loader
├── 🐍 dataset_manager.py          # Dataset generation
├── 🐍 comparison_engine.py        # Algorithm comparison framework
├── 🐍 run_full_comparison.py      # Main execution script
└── 🐍 visualize_route.py          # Route visualization
```

---

## 🧬 Genetic Algorithm Details

### Chromosome Representation
```python
chromosome = [(lat₁, lon₁), (lat₂, lon₂), ..., (latₙ, lonₙ)]
# List of intermediate waypoints between origin and destination
```

### Key Parameters
- **Population**: 80 individuals
- **Generations**: 200 (with early stopping)
- **Selection**: Tournament (k=3)
- **Crossover**: Single-point (85% rate)
- **Mutation**: Adaptive Gaussian (30% → 5%)
- **Elitism**: Top 6 preserved

### Fitness Function
```
Minimize: Total Fuel Consumption (kg)
Subject to: Spatial bounds, environmental constraints
```

**See [docs/genetic_algorithm_methodology.md](docs/genetic_algorithm_methodology.md) for complete details.**

---

## 🌊 Environmental Data

### Original Dataset
- **ERA5**: Wind (u10, v10), Waves (swh, mwd, mwp)
- **HYCOM**: Ocean currents (water_u, water_v)
- **Coverage**: Arabian Sea (5°N-20°N, 60°E-80°E)
- **Period**: 2022
- **Resolution**: 0.25° (ERA5), 0.08° (HYCOM)

### Synthetic Dataset
- **Wind**: Weibull distribution
- **Waves**: Rayleigh distribution
- **Currents**: Gaussian distribution
- **Scenarios**: Calm, Moderate, Rough

---

## 🧪 Test Scenarios

1. **Short Route**: Mumbai → Goa (450 km)
2. **Medium Route**: Chennai → Colombo (750 km)
3. **Long Route**: Mumbai → Maldives (1650 km)
4. **Coastal**: Kochi → Mangalore (350 km)
5. **Diagonal**: Mumbai → Chennai (1350 km)

**Customize**: Edit `datasets/test_cases/route_scenarios.json`

---

## 📈 Visualization Examples

### Generated Outputs

1. **Fuel Comparison Chart**: Bar chart with % improvements
2. **Computation Time**: Algorithm efficiency comparison
3. **Multi-Metric Comparison**: Fuel, time, waypoints
4. **Convergence Plots**: GA/PSO optimization progress
5. **Interactive Maps**: Route overlays with environmental data

**Generate visualizations**:
```bash
python visualizations/route_comparator.py --results results/raw_data/comparison_results_*.json
```

---

## 🔬 Methodology

### Fuel Consumption Model

```
Fuel (kg) = Power (kW) × Time (h) × SFC (g/kWh) / 1000

where:
    Power = Base_Power × Wind_Multiplier × Wave_Multiplier × Safety_Penalty
    Time = Distance / Ground_Speed
    Ground_Speed = Vessel_Speed + Current_Component
```

### Environmental Effects
- **Wind**: +4% resistance per 10 knots headwind
- **Waves**: +6% resistance per 1m wave height
- **Safety**: 1.5× penalty for waves ≥4m
- **Currents**: Affect ground speed directly

---

## 📊 Algorithm Comparison

| Algorithm | Fuel Efficiency | Speed | Optimality | Flexibility |
|-----------|----------------|-------|------------|-------------|
| **GA** | ★★★★☆ | ★★☆☆☆ | Heuristic | ★★★★★ |
| **Dijkstra** | ★★★★★ | ★☆☆☆☆ | Optimal* | ★★☆☆☆ |
| **A*** | ★★★★★ | ★★★☆☆ | Optimal* | ★★☆☆☆ |
| **PSO** | ★★★★☆ | ★★★☆☆ | Heuristic | ★★★★☆ |

*Optimal for discretized grid; discretization introduces approximation

---

## 📚 Documentation

### For Researchers
- **[Genetic Algorithm Methodology](docs/genetic_algorithm_methodology.md)**: Complete GA explanation with math
- **[Project Documentation](docs/project_documentation.md)**: Full research documentation
- **[Dataset Documentation](datasets/dataset_documentation.md)**: Data sources and generation

### For Developers
- **Code Comments**: Extensive inline documentation
- **Docstrings**: All functions documented
- **Type Hints**: Python 3.6+ type annotations

---

## 🎓 Academic Use

### Citation

If you use this work in your research, please cite:

```bibtex
@software{ship_route_optimization_2026,
  title = {Ship Route Optimization: Genetic Algorithm-Based Maritime Routing},
  author = {[Your Name]},
  year = {2026},
  url = {[Your Repository URL]}
}
```

### References

1. Holland, J. H. (1992). *Adaptation in Natural and Artificial Systems*. MIT Press.
2. Tsou, M. C. (2013). "Genetic algorithms for ship routing optimization." *Expert Systems with Applications*, 40(2), 623-632.
3. Hersbach, H., et al. (2020). "The ERA5 global reanalysis." *QJRMS*, 146(730), 1999-2049.

---

## 🛠️ Advanced Usage

### Custom Vessel Parameters

```python
from fuel_model import evaluate_route

vessel = {
    "service_speed": 20.0,  # knots
    "power_kw": 15000.0,    # kW
    "sfc_g_per_kwh": 195.0  # g/kWh
}

result = evaluate_route(origin, waypoints, destination, vessel)
```

### Custom GA Parameters

```python
from ga_route_optimizer import run_ga

result = run_ga(
    origin, destination, vessel,
    waypoint_count=6,
    pop_size=100,
    gens=300,
    stop_save_pct=25.0
)
```

---

## 🐛 Troubleshooting

### Common Issues

**1. "preprocess.get_environment not found"**
```bash
# Run preprocess.py first to load environmental data
python preprocess.py
```

**2. "No module named 'xarray'"**
```bash
pip install xarray netCDF4
```

**3. "Memory Error"**
```bash
# Environmental data is large (3.6GB). Ensure sufficient RAM (8GB+ recommended)
```

---

## 🔮 Future Enhancements

- [ ] Multi-objective optimization (fuel + time + safety)
- [ ] Dynamic routing with weather forecasts
- [ ] Obstacle avoidance (land masses, restricted zones)
- [ ] Hybrid GA-local search
- [ ] Real-time route updates
- [ ] GPU acceleration for fitness evaluation

---

## 📝 License

MIT License - see LICENSE file for details

---

## 👥 Contributors

- **[Your Name]** - PhD Researcher
- **Advisor**: [Advisor Name]
- **Institution**: [Your Institution]

---

## 📧 Contact

For questions or collaboration:
- **Email**: [your.email@university.edu]
- **GitHub**: [Your GitHub]
- **LinkedIn**: [Your LinkedIn]

---

## 🙏 Acknowledgments

- **ECMWF** for ERA5 reanalysis data
- **Naval Research Laboratory** for HYCOM data
- **Python Community** for excellent scientific libraries

---

**Last Updated**: 2026-01-30  
**Version**: 1.0  
**Status**: ✅ Complete and Ready for Research

---

<div align="center">

**⭐ Star this repository if you find it useful for your research! ⭐**

</div>
"# sustainable-route-planning-in-maritime-transport" 
"# sustainable-route-planning-in-maritime-transport" 
#   s u s t a i n a b l e - r o u t e - p l a n n i n g - i n - m a r i t i m e - t r a n s p o r t  
 #   s u s t a i n a b l e - r o u t e - p l a n n i n g - i n - m a r i t i m e - t r a n s p o r t  
 "# sustainable-route-planning-in-maritime-transport" 
#   s u s t a i n a b l e - r o u t e - p l a n n i n g - i n - m a r i t i m e - t r a n s p o r t  
 