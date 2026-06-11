# Genetic Algorithm Methodology for Maritime Route Optimization

## 1. Introduction to Genetic Algorithms

### Biological Inspiration

Genetic Algorithms (GAs) are optimization techniques inspired by the process of natural selection and evolution. They mimic biological evolution through:

- **Population**: A collection of candidate solutions
- **Chromosomes**: Encoded representations of solutions
- **Fitness**: Quality measure of each solution
- **Selection**: Survival of the fittest individuals
- **Crossover**: Combination of parent solutions
- **Mutation**: Random variations for diversity

### Suitability for Maritime Routing

GAs are particularly well-suited for ship route optimization because:

1. **Non-linear Objective Function**: Fuel consumption depends on complex interactions between wind, waves, currents, and vessel dynamics
2. **Large Search Space**: Continuous waypoint coordinates create vast solution spaces
3. **Multiple Local Optima**: Environmental conditions create many locally optimal routes
4. **No Gradient Information**: Environmental data is discrete and non-differentiable
5. **Constraint Handling**: GAs naturally handle spatial bounds and route validity

---

## 2. Chromosome Representation

### Encoding Scheme

Each chromosome represents a complete route as a **list of intermediate waypoints**:

```
Chromosome = [(lat₁, lon₁), (lat₂, lon₂), ..., (latₙ, lonₙ)]
```

Where:
- `n` = number of intermediate waypoints (typically 4-6)
- Each waypoint is a tuple of (latitude, longitude) in decimal degrees
- Origin and destination are fixed (not part of chromosome)

### Variable-Length Chromosomes

The implementation supports variable waypoint counts, allowing the algorithm to explore routes of different complexities.

**Example**:
```python
# 4-waypoint route from Mumbai to Goa
chromosome = [
    (18.5, 72.9),  # Waypoint 1
    (17.8, 73.2),  # Waypoint 2
    (16.9, 73.5),  # Waypoint 3
    (16.2, 73.8)   # Waypoint 4
]
```

---

## 3. Genetic Operators

### 3.1 Selection: Tournament Selection

**Purpose**: Select parent chromosomes for reproduction based on fitness.

**Method**: Tournament Selection with k=3

**Algorithm**:
1. Randomly select k=3 individuals from population
2. Choose the individual with best (lowest) fuel consumption
3. Return a copy of the selected individual

**Mathematical Formulation**:

Let P = {p₁, p₂, ..., pₙ} be the population with fitness values F = {f₁, f₂, ..., fₙ}.

For tournament of size k:
```
T = random_sample(P, k)
winner = argmin(f_i) for p_i ∈ T
```

**Selection Pressure vs. Diversity**:
- Larger k → Higher selection pressure → Faster convergence → Risk of premature convergence
- Smaller k → Lower selection pressure → More diversity → Slower convergence
- k=3 provides balanced trade-off

**Code Implementation**:
```python
def tournament_select(pop, fits, k=3):
    idxs = random.sample(range(len(pop)), k)
    best = min(idxs, key=lambda i: fits[i])
    return [tuple(wp) for wp in pop[best]]  # Deep copy
```

---

### 3.2 Crossover: Single-Point Crossover

**Purpose**: Combine genetic material from two parents to create offspring.

**Method**: Single-point crossover with 85% probability

**Algorithm**:
1. With probability 0.85, perform crossover; otherwise return copies of parents
2. Select random crossover point between 1 and n-1
3. Swap waypoint sequences after crossover point

**Mathematical Formulation**:

Given parents A = [a₁, a₂, ..., aₙ] and B = [b₁, b₂, ..., bₙ]:

Select crossover point c ∈ [1, n-1]:
```
Child₁ = [a₁, ..., aₖ, b_{k+1}, ..., bₙ]
Child₂ = [b₁, ..., bₖ, a_{k+1}, ..., aₙ]
```

**Example**:
```
Parent A: [(18.5, 72.9), (17.8, 73.2), (16.9, 73.5), (16.2, 73.8)]
Parent B: [(18.3, 73.1), (17.5, 73.4), (16.7, 73.7), (16.0, 74.0)]
Crossover point: 2

Child 1: [(18.5, 72.9), (17.8, 73.2), (16.7, 73.7), (16.0, 74.0)]
Child 2: [(18.3, 73.1), (17.5, 73.4), (16.9, 73.5), (16.2, 73.8)]
```

**Waypoint Inheritance**:
- First part of route from one parent
- Second part from other parent
- Maintains partial route structures

**Code Implementation**:
```python
def crossover(a, b):
    if random.random() > CROSSOVER_RATE:  # 0.85
        return a.copy(), b.copy()
    n = len(a)
    if n <= 1:
        return a.copy(), b.copy()
    pt = random.randint(1, n-1)
    c1 = a[:pt] + b[pt:]
    c2 = b[:pt] + a[pt:]
    return c1, c2
```

---

### 3.3 Mutation: Gaussian Perturbation with Adaptive Rate

**Purpose**: Introduce random variations to maintain genetic diversity and explore new solutions.

**Method**: Gaussian perturbation with adaptive mutation rate

**Algorithm**:
1. For each waypoint in chromosome:
   - With probability `mutation_rate`, perturb the waypoint
   - Add Gaussian noise to latitude and longitude
   - Clamp to bounding box

**Mathematical Formulation**:

For waypoint (lat, lon):
```
If random() < mutation_rate:
    lat' = clamp(lat + δ_lat, south, north)
    lon' = clamp(lon + δ_lon, west, east)
    
where δ_lat, δ_lon ~ Uniform(-σ, σ)
      σ = WAYPOINT_JITTER_DEG = 0.8°
```

**Adaptive Mutation Rate**:

The mutation rate decreases linearly over generations:

```
mutation_rate(gen) = max(MIN_RATE, BASE_RATE × (1 - gen/MAX_GEN))

where:
    BASE_RATE = 0.30 (30%)
    MIN_RATE = 0.05 (5%)
    MAX_GEN = total generations
```

**Rationale**:
- **Early generations**: High mutation (30%) → Exploration
- **Late generations**: Low mutation (5%) → Exploitation/Fine-tuning

**Spatial Bounds Enforcement**:

All mutated waypoints are clamped to the bounding box:
```
lat ∈ [SOUTH, NORTH]
lon ∈ [WEST, EAST]
```

**Code Implementation**:
```python
def mutate(indiv, bbox, mutation_rate):
    north, south, west, east = bbox
    out = []
    for (lat, lon) in indiv:
        if random.random() < mutation_rate:
            dlat = random.uniform(-JITTER, JITTER)
            dlon = random.uniform(-JITTER, JITTER)
            out.append((
                clamp(lat + dlat, south, north),
                clamp(lon + dlon, west, east)
            ))
        else:
            out.append((lat, lon))
    return out
```

---

## 4. Fitness Function

### Objective

**Minimize total fuel consumption** for the complete route.

### Calculation

The fitness of a chromosome is the total fuel required to traverse the route:

```
fitness(chromosome) = Σ fuel_segment(waypoint_i, waypoint_{i+1})
```

Where the route is: Origin → Waypoint₁ → ... → Waypointₙ → Destination

### Fuel Segment Calculation

Each segment's fuel consumption is calculated using the physics-based fuel model:

```python
fuel_segment(lat1, lon1, lat2, lon2) = 
    power_kW × time_h × (SFC_g/kWh / 1000)
```

Where:
- **power_kW**: Engine power adjusted for environmental conditions
- **time_h**: Travel time based on distance and speed
- **SFC**: Specific Fuel Consumption (g/kWh)

### Environmental Factors

The fuel model incorporates:

1. **Wind Effect**: Headwind increases resistance
   ```
   wind_multiplier = 1 + 0.04 × (headwind_knots / 10)
   ```

2. **Wave Effect**: Wave height increases resistance
   ```
   wave_multiplier = 1 + 0.06 × wave_height_m
   ```

3. **Current Effect**: Current affects ground speed
   ```
   ground_speed = vessel_speed + current_component
   ```

4. **Safety Penalty**: High waves trigger safety reduction
   ```
   if wave_height ≥ 4m: safety_penalty = 1.5
   ```

### Constraint Handling

**Invalid Routes** (e.g., fuel calculation errors, NaN values):
```
fitness = ∞
```

This ensures invalid routes are never selected.

### Fitness Caching

To improve computational efficiency:
- Each unique route is evaluated once
- Results stored in hash map
- Cache key: rounded waypoint coordinates

**Performance Impact**:
- Typical cache hit rate: 40-60%
- Reduces redundant environmental data queries

---

## 5. Advanced Mechanisms

### 5.1 Elitism

**Purpose**: Preserve best solutions across generations.

**Implementation**: Top K=6 individuals automatically survive to next generation.

**Benefits**:
- Guarantees monotonic improvement
- Prevents loss of best solution due to stochastic operations
- Accelerates convergence

**Mathematical Formulation**:
```
Let P_t = population at generation t
Let F_t = fitness values at generation t

Elite_t = {p_i | f_i ∈ top_k(F_t)}

P_{t+1} = Elite_t ∪ Offspring_t
```

---

### 5.2 Adaptive Mutation Rate

**Purpose**: Balance exploration and exploitation over time.

**Schedule**: Linear decrease from 30% to 5%

**Formula**:
```
μ(t) = max(μ_min, μ_base × (1 - t/T))

where:
    μ_base = 0.30
    μ_min = 0.05
    t = current generation
    T = total generations
```

**Visualization**:
```
Mutation Rate
0.30 |●
     |  ●
     |    ●
     |      ●
0.15 |        ●
     |          ●
     |            ●
0.05 |              ●●●●●●●●●●
     +---------------------------
     0              100        200
              Generation
```

---

### 5.3 Early Stopping

**Criteria**:

1. **Fuel Savings Target**: Stop if savings ≥ 20%
   ```
   savings% = 100 × (baseline_fuel - best_fuel) / baseline_fuel
   if savings% ≥ 20%: STOP
   ```

2. **Stagnation Detection**: Stop if no improvement for 30 generations
   ```
   if generations_without_improvement ≥ 30: STOP
   ```

**Benefits**:
- Prevents unnecessary computation
- Adapts to problem difficulty
- Typical early stop: 80-150 generations (out of 200)

---

## 6. Step-by-Step GA Process

### Flowchart

```
START
  ↓
[1] Initialize Population
  • Baseline route (straight line)
  • Jittered variants of baseline
  • Random routes
  ↓
[2] Evaluate Fitness
  • Calculate fuel for each route
  • Cache results
  ↓
[3] Check Termination
  • Max generations reached?
  • Savings target met?
  • Stagnation detected?
  → YES → [END]
  → NO → Continue
  ↓
[4] Selection
  • Tournament selection (k=3)
  • Select parents
  ↓
[5] Crossover
  • Single-point crossover (85%)
  • Create offspring
  ↓
[6] Mutation
  • Gaussian perturbation
  • Adaptive rate
  ↓
[7] Elitism
  • Preserve top 6 individuals
  ↓
[8] Form New Population
  • Elites + Offspring
  ↓
[9] Update Best Solution
  • Track global best
  • Log improvements
  ↓
[10] Adapt Parameters
  • Decrease mutation rate
  ↓
Return to [2]
```

### Pseudocode

```
ALGORITHM: Genetic Algorithm for Ship Route Optimization

INPUT:
    origin, destination: (lat, lon) coordinates
    vessel: vessel parameters
    waypoint_count: number of intermediate waypoints
    pop_size: population size
    max_gen: maximum generations

OUTPUT:
    best_route: optimized waypoint sequence
    best_fuel: minimum fuel consumption

PROCEDURE:
1. Initialize
    baseline_fuel ← evaluate_route(origin, [], destination)
    population ← seed_population(origin, destination, waypoint_count, pop_size)
    fitnesses ← [evaluate(indiv) for indiv in population]
    best_indiv ← population[argmin(fitnesses)]
    best_fuel ← min(fitnesses)
    stagnation ← 0

2. FOR gen = 1 TO max_gen:
    
    a. Create new population
        new_pop ← []
        
    b. Elitism: Add top K individuals
        ranked ← sort_indices(fitnesses)
        FOR i = 0 TO K-1:
            new_pop.append(population[ranked[i]])
    
    c. Generate offspring
        WHILE len(new_pop) < pop_size:
            parent_a ← tournament_select(population, fitnesses, k=3)
            parent_b ← tournament_select(population, fitnesses, k=3)
            child1, child2 ← crossover(parent_a, parent_b)
            child1 ← mutate(child1, mutation_rate)
            child2 ← mutate(child2, mutation_rate)
            new_pop.append(child1)
            IF len(new_pop) < pop_size:
                new_pop.append(child2)
    
    d. Replace population
        population ← new_pop
        fitnesses ← [evaluate(indiv) for indiv in population]
    
    e. Update best solution
        gen_best_fuel ← min(fitnesses)
        IF gen_best_fuel < best_fuel:
            best_fuel ← gen_best_fuel
            best_indiv ← population[argmin(fitnesses)]
            stagnation ← 0
            PRINT "New best: {best_fuel} kg"
        ELSE:
            stagnation ← stagnation + 1
    
    f. Adapt mutation rate
        mutation_rate ← max(MIN_RATE, BASE_RATE × (1 - gen/max_gen))
    
    g. Check early stopping
        savings_pct ← 100 × (baseline_fuel - best_fuel) / baseline_fuel
        IF savings_pct ≥ REQUIRED_SAVINGS:
            PRINT "Target savings achieved"
            BREAK
        IF stagnation ≥ STAGNATION_LIMIT:
            PRINT "Stagnation detected"
            BREAK

3. RETURN best_indiv, best_fuel
```

---

## 7. Convergence Criteria

### Primary Criteria

1. **Maximum Generations**: 200 iterations
2. **Fuel Savings Target**: ≥20% improvement over baseline
3. **Stagnation**: No improvement for 30 consecutive generations

### Convergence Behavior

**Typical Convergence Pattern**:
```
Fuel (kg)
8000 |●
     |  ●
     |    ●●
6000 |       ●●●
     |          ●●●●
4000 |              ●●●●●●●●●●●●●●●●●●●
     +----------------------------------------
     0        50       100      150      200
                  Generation
```

**Phases**:
1. **Rapid Improvement** (Gen 0-30): Exploration of search space
2. **Gradual Refinement** (Gen 30-100): Exploitation of promising regions
3. **Fine-Tuning** (Gen 100+): Local optimization

---

## 8. Parameter Configuration

### Recommended Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Population Size | 80 | Balance between diversity and computation |
| Generations | 200 | Sufficient for convergence |
| Elitism (K) | 6 | ~7.5% of population |
| Tournament Size | 3 | Moderate selection pressure |
| Crossover Rate | 0.85 | High recombination |
| Base Mutation Rate | 0.30 | High initial exploration |
| Min Mutation Rate | 0.05 | Low final exploitation |
| Waypoints | 4-6 | Route complexity vs. computation |

### Sensitivity Analysis

**Population Size**:
- Too small (<40): Premature convergence
- Too large (>200): Slow convergence, high computation

**Mutation Rate**:
- Too high: Random search, no convergence
- Too low: Premature convergence to local optimum

---

## 9. Advantages and Limitations

### Advantages

✓ **Global Search**: Explores multiple regions simultaneously  
✓ **No Gradient Required**: Works with discrete environmental data  
✓ **Handles Non-linearity**: Effective for complex fuel models  
✓ **Parallelizable**: Fitness evaluations are independent  
✓ **Flexible**: Easily incorporates new constraints  

### Limitations

✗ **Computational Cost**: Requires many fitness evaluations  
✗ **Parameter Sensitivity**: Performance depends on parameter tuning  
✗ **No Optimality Guarantee**: Heuristic method  
✗ **Stochastic**: Results vary between runs  

---

## 10. Comparison with Other Algorithms

| Aspect | GA | Dijkstra | A* | PSO |
|--------|----|-----------|----|-----|
| Search Type | Population-based | Systematic | Systematic | Swarm-based |
| Optimality | Heuristic | Optimal* | Optimal* | Heuristic |
| Computation | High | Very High | High | Medium |
| Flexibility | High | Low | Low | High |
| Parallelization | Easy | Difficult | Difficult | Easy |

*Optimal only for discretized grid; discretization introduces approximation error.

---

## 11. Implementation Details

### Software Stack
- **Language**: Python 3.6+
- **Libraries**: NumPy, xarray (environmental data), DEAP (optional)
- **Environmental Data**: ERA5 (wind/waves), HYCOM (currents)

### Computational Requirements
- **Memory**: ~500 MB (for environmental data)
- **Runtime**: 2-5 minutes per route (population=80, generations=200)
- **Parallelization**: Fitness evaluations can be parallelized

---

## 12. References

1. Holland, J. H. (1992). *Adaptation in Natural and Artificial Systems*. MIT Press.
2. Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*. Addison-Wesley.
3. Tsou, M. C. (2013). "Genetic algorithms for ship routing optimization." *Expert Systems with Applications*, 40(2), 623-632.
4. Szlapczynska, J., & Smierzchalski, R. (2009). "Multicriteria optimisation in weather routing." *Marine Navigation and Safety of Sea Transportation*, 393-400.

---

**Document Version**: 1.0  
**Last Updated**: 2026-01-30  
**Author**: Ship Route Optimization Research Team
