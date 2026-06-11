# Dataset Documentation

## 1. Original Dataset

### Source
- **ERA5 Reanalysis**: European Centre for Medium-Range Weather Forecasts (ECMWF)
- **HYCOM**: Hybrid Coordinate Ocean Model

### Temporal Coverage
- Year: 2022
- Temporal resolution: Hourly (ERA5), Daily (HYCOM)

### Spatial Coverage
- Region: Arabian Sea
- Bounding Box:
  - North: 20°N
  - South: 5°N
  - West: 60°E
  - East: 80°E

### Resolution
- ERA5: 0.25° x 0.25° (~25 km)
- HYCOM: 0.08° x 0.08° (~8 km)

### Variables

#### Wind (ERA5)
- `u10`: 10m U-component of wind (m/s)
- `v10`: 10m V-component of wind (m/s)

#### Waves (ERA5)
- `swh`: Significant wave height (m)
- `mwd`: Mean wave direction (°)
- `mwp`: Mean wave period (s)

#### Ocean Currents (HYCOM)
- `water_u`: Eastward current velocity (m/s)
- `water_v`: Northward current velocity (m/s)

### Statistical Summary


## 2. Synthetic Dataset

### Purpose
Synthetic datasets are generated to:
1. Test algorithm performance under controlled conditions
2. Simulate extreme weather scenarios not present in original data
3. Conduct sensitivity analysis
4. Validate model behavior across parameter ranges

### Generation Methodology

#### Wind Data
- **Distribution**: Weibull distribution
- **Parameters**: Shape (k) and scale (lambda) vary by scenario
- **Spatial Correlation**: Gaussian smoothing (sigma=2.0)
- **Rationale**: Weibull distribution accurately models wind speed in maritime environments

#### Wave Data
- **Distribution**: Rayleigh distribution
- **Parameters**: Scale parameter varies by scenario
- **Spatial Correlation**: Gaussian smoothing (sigma=2.5)
- **Rationale**: Rayleigh distribution is standard for significant wave height modeling

#### Current Data
- **Distribution**: Gaussian (Normal) distribution
- **Parameters**: Mean=0, standard deviation varies by scenario
- **Spatial Correlation**: Gaussian smoothing (sigma=3.0)
- **Rationale**: Ocean currents exhibit approximately normal velocity distributions

### Scenarios

#### Calm Scenario
- Wind: Weibull(k=2.0, lambda=4.0) -> Mean ~3.5 m/s
- Waves: Rayleigh(sigma=0.8) -> Mean ~1.0 m
- Currents: Normal(mu=0, sigma=0.15) -> Mean ~0.15 m/s

#### Moderate Scenario (Baseline)
- Wind: Weibull(k=2.0, lambda=7.0) -> Mean ~6.2 m/s
- Waves: Rayleigh(sigma=1.5) -> Mean ~1.9 m
- Currents: Normal(mu=0, sigma=0.30) -> Mean ~0.30 m/s

#### Rough Scenario
- Wind: Weibull(k=1.8, lambda=12.0) -> Mean ~10.7 m/s
- Waves: Rayleigh(sigma=3.0) -> Mean ~3.8 m
- Currents: Normal(mu=0, sigma=0.50) -> Mean ~0.50 m/s

### Validation
Synthetic data distributions are validated against original data statistics to ensure realism.

## 3. Dataset Separation

### Why Separate Datasets?

**Original Dataset**:
- Used for real-world validation
- Demonstrates practical applicability
- Contains actual meteorological patterns

**Synthetic Dataset**:
- Enables controlled experiments
- Tests algorithm robustness
- Explores edge cases
- Reproducible research

### Usage Guidelines

1. **Algorithm Development**: Use synthetic data for initial testing
2. **Performance Comparison**: Run all algorithms on both original and synthetic data
3. **Validation**: Final validation should use original data
4. **Publication**: Report results from both datasets to demonstrate generalizability

## 4. Data Access

### Original Data Files
- `Data/data_stream-oper_stepType-instant.nc` (ERA5 wind/wave)
- `Data/data_stream-wave_stepType-instant.nc` (ERA5 wave)
- `Data/uv3z_2022.nc4` (HYCOM currents)

### Synthetic Data Files
- `datasets/synthetic/scenario_calm.nc`
- `datasets/synthetic/scenario_moderate.nc`
- `datasets/synthetic/scenario_rough.nc`

### Statistics Files
- `datasets/original/statistics.json`
- `datasets/synthetic/statistics_*.json`

---

*Generated: 2026-02-28 13:46:34*
