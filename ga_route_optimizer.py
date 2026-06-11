    # ga_route_optimizer.py
    """
    Improved GA Route Optimizer
    - Seeds population with baseline (straight-waypoints) + jittered variations
    - Shows Baseline fuel and Initial best fuel
    - Fitness caching to speed up repeated evals
    - Variable number of waypoints
    - Adaptive mutation rate, elitism, early stopping on stagnation or required saving
    - Saves best_route.csv and best_history.csv

    Usage:
    """

    import random
    import math
    import csv
    import time
    from typing import List, Tuple, Dict


    try:
        from fuel_model import evaluate_route, get_vessel_params
    except Exception as e:
        raise RuntimeError("Ensure fuel_model.py defines evaluate_route() and get_vessel().") from e


    try:
        from preprocess import NORTH, SOUTH, WEST, EAST
        HAVE_PREPROCESS_BBOX = True
    except Exception:
        NORTH = SOUTH = WEST = EAST = None
        HAVE_PREPROCESS_BBOX = False

    # ---------------- GA CONFIG (adjust to experiment) ----------------
    POPULATION_SIZE = 80         # 40-200 depending on compute time
    NUM_GENERATIONS = 200        # 100-500 for more improvement
    ELITISM_K = 6
    TOURNAMENT_K = 3
    CROSSOVER_RATE = 0.85
    BASE_MUTATION_RATE = 0.30    # starting mutation probability
    MIN_MUTATION_RATE = 0.05
    MAX_WAYPOINTS = 6            # number of intermediate waypoints to allow (user configurable at runtime)
    WAYPOINT_JITTER_DEG = 0.8    # jitter degrees when seeding/mutating
    STOP_IF_SAVE_PCT = 20.0      # stop early if saving >= 20%
    STAGNATION_LIMIT = 30        # stop if no improvement for this many gens
    RANDOM_SEED = 42
    random.seed(RANDOM_SEED)
    # ------------------------------------------------------------------

    # ---------- geometry / helpers ----------
    def clamp(x, a, b):
        return max(a, min(b, x))

    def haversine_km(lat1, lon1, lat2, lon2):
        R = 6371.0
        phi1 = math.radians(lat1); phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dl = math.radians(lon2 - lon1)
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dl/2)**2
        return 2 * R * math.asin(math.sqrt(a))

    def straight_waypoints(origin: Tuple[float,float], dest: Tuple[float,float], n: int) -> List[Tuple[float,float]]:
        # return n waypoints equally spaced between origin and dest (not including origin/dest)
        (lat1, lon1), (lat2, lon2) = origin, dest
        pts = []
        for i in range(1, n+1):
            t = i / (n+1)
            pts.append((lat1 + t*(lat2-lat1), lon1 + t*(lon2-lon1)))
        return pts

    def bbox_for_sampling(origin, dest, margin_deg=2.0):
        if HAVE_PREPROCESS_BBOX and None not in (NORTH,SOUTH,WEST,EAST):
            return (NORTH, SOUTH, WEST, EAST)
        latmin = min(origin[0], dest[0]) - margin_deg
        latmax = max(origin[0], dest[0]) + margin_deg
        lonmin = min(origin[1], dest[1]) - margin_deg
        lonmax = max(origin[1], dest[1]) + margin_deg
        return (latmax, latmin, lonmin, lonmax)

    def random_point_in_bbox(north, south, west, east):
        lat = random.uniform(south, north) if south < north else random.uniform(north, south)
        lon = random.uniform(west, east)
        return (lat, lon)

    # ---------- population / chromosome ----------
    # Chromosome is list of waypoints: List[(lat,lon)] of length = waypoint_count

    def seed_population(origin, dest, waypoint_count, pop_size, bbox):
        north, south, west, east = bbox
        population = []

        # 1) straight route (exact)
        straight = straight_waypoints(origin, dest, waypoint_count)
        population.append(straight)

        # 2) noisy variants of straight
        for k in range(min(8, pop_size//6)):
            noisy = []
            for (lat, lon) in straight:
                dlat = random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
                dlon = random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
                noisy.append((clamp(lat + dlat, south, north), clamp(lon + dlon, west, east)))
            population.append(noisy)

        # 3) more random routes (ensures diversity)
        while len(population) < pop_size:
            indiv = [random_point_in_bbox(north, south, west, east) for _ in range(waypoint_count)]
            population.append(indiv)
        return population

    # ---------- fitness (with caching) ----------
    fitness_cache: Dict[str, float] = {}
    eval_cache_hits = 0
    eval_cache_misses = 0

    def route_key(origin, waypoints, dest):
        # stable key for caching: round to 6 decimals to reduce floating noise
        pts = [origin] + waypoints + [dest]
        return "|".join([f"{round(p[0],6)},{round(p[1],6)}" for p in pts])

    def fitness_of_route(origin, waypoints, dest, vessel):
        global eval_cache_hits, eval_cache_misses
        key = route_key(origin, waypoints, dest)
        if key in fitness_cache:
            eval_cache_hits += 1
            return fitness_cache[key]
        eval_cache_misses += 1
        try:
            res = evaluate_route(origin, waypoints, dest, vessel)
            fuel = res["total_fuel_kg"]
            if fuel is None or (isinstance(fuel, float) and math.isnan(fuel)):
                val = float("inf")
            else:
                val = float(fuel)
        except Exception as e:
            print("Eval error:", e)
            val = float("inf")
        fitness_cache[key] = val
        return val

    # ---------- GA operators ----------
    def tournament_select(pop, fits, k=3):
        idxs = random.sample(range(len(pop)), k)
        best = min(idxs, key=lambda i: fits[i])
        # return deep copy
        return [tuple(wp) for wp in pop[best]]

    def crossover(a: List[Tuple[float,float]], b: List[Tuple[float,float]]):
        if random.random() > CROSSOVER_RATE:
            return a.copy(), b.copy()
        n = len(a)
        if n <= 1:
            return a.copy(), b.copy()
        pt = random.randint(1, n-1)
        c1 = a[:pt] + b[pt:]
        c2 = b[:pt] + a[pt:]
        return c1, c2

    def mutate(indiv: List[Tuple[float,float]], bbox, mutation_rate):
        north, south, west, east = bbox
        out = []
        for (lat, lon) in indiv:
            if random.random() < mutation_rate:
                dlat = random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
                dlon = random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
                out.append((clamp(lat + dlat, south, north), clamp(lon + dlon, west, east)))
            else:
                out.append((lat, lon))
        return out

    # ---------- GA main ----------
    def run_ga(origin, dest, vessel, waypoint_count=4,
            pop_size=POPULATION_SIZE, gens=NUM_GENERATIONS,
            stop_save_pct=STOP_IF_SAVE_PCT):
        bbox = bbox_for_sampling(origin, dest)
        north, south, west, east = bbox
        print(f"Sampling bbox (N,S,W,E) = {(north,south,west,east)}")
        print(f"Waypoint count = {waypoint_count}, POP={pop_size}, GENS={gens}")

        # Baseline (straight line)
        baseline_eval = evaluate_route(origin, [], dest, vessel)
        baseline_fuel = baseline_eval["total_fuel_kg"]
        baseline_co2 = baseline_eval["total_co2_kg"]
        baseline_time = baseline_eval["total_time_h"]
        print(f"\nBaseline (straight) fuel = {baseline_fuel:.3f} kg, CO2 = {baseline_co2:.3f} kg, Time = {baseline_time:.3f} h")

        # Seed pop
        population = seed_population(origin, dest, waypoint_count, pop_size, bbox)

        # evaluate initial fitnesses and print initial best
        fitnesses = [fitness_of_route(origin, indiv, dest, vessel) for indiv in population]
        initial_best_idx = int(min(range(len(fitnesses)), key=lambda i: fitnesses[i]))
        initial_best_fuel = fitnesses[initial_best_idx]
        print(f"Initial best fuel (seeded population) = {initial_best_fuel:.3f} kg")

        best_indiv = population[initial_best_idx]
        best_fuel = initial_best_fuel
        best_eval = evaluate_route(origin, best_indiv, dest, vessel)

        history = [(0, best_fuel)]
        stagnation = 0

        start_time = time.time()
        mutation_rate = BASE_MUTATION_RATE

        for gen in range(1, gens+1):
            new_pop = []

            # elitism: keep top K
            ranked = sorted(range(len(population)), key=lambda i: fitnesses[i])
            for k in range(min(ELITISM_K, len(ranked))):
                new_pop.append(population[ranked[k]])

            # fill rest
            while len(new_pop) < pop_size:
                parent_a = tournament_select(population, fitnesses, TOURNAMENT_K)
                parent_b = tournament_select(population, fitnesses, TOURNAMENT_K)
                child1, child2 = crossover(parent_a, parent_b)
                child1 = mutate(child1, bbox, mutation_rate)
                child2 = mutate(child2, bbox, mutation_rate)
                new_pop.append(child1)
                if len(new_pop) < pop_size:
                    new_pop.append(child2)

            population = new_pop
            fitnesses = [fitness_of_route(origin, indiv, dest, vessel) for indiv in population]

            # find generation best
            gen_best_idx = int(min(range(len(fitnesses)), key=lambda i: fitnesses[i]))
            gen_best_fuel = fitnesses[gen_best_idx]
            gen_best_indiv = population[gen_best_idx]

            # improve?
            if gen_best_fuel + 1e-9 < best_fuel:
                best_fuel = gen_best_fuel
                best_indiv = gen_best_indiv
                best_eval = evaluate_route(origin, best_indiv, dest, vessel)
                stagnation = 0
                print(f"[Gen {gen}] New best fuel = {best_fuel:.3f} kg")
            else:
                stagnation += 1

            history.append((gen, best_fuel))

            # adaptive mutation: reduce gradually to fine-tune
            mutation_rate = max(MIN_MUTATION_RATE, BASE_MUTATION_RATE * (1 - gen / gens))

            # early stop if achieved required saving
            saved_pct = 100.0 * (baseline_fuel - best_fuel) / baseline_fuel if baseline_fuel>0 else 0.0
            if saved_pct >= stop_save_pct:
                print(f"Required saving {stop_save_pct}% achieved at generation {gen} (saved {saved_pct:.2f}%). Stopping.")
                break

            if stagnation >= STAGNATION_LIMIT:
                print(f"No improvement for {stagnation} generations—stopping early at gen {gen}.")
                break

        elapsed = time.time() - start_time
        print(f"\nGA finished in {elapsed:.1f}s. Best fuel = {best_fuel:.3f} kg (initial {initial_best_fuel:.3f} kg)")

        # final evaluate (already done) -> best_eval
        final_saved_pct = 100.0 * (baseline_fuel - best_fuel) / baseline_fuel if baseline_fuel>0 else 0.0

        # save best route CSV
        pts = [origin] + best_indiv + [dest]
        with open("best_route.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["lat", "lon"])
            for lat, lon in pts:
                w.writerow([lat, lon])

        # save history
        with open("best_history.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["gen", "best_fuel_kg"])
            for g, val in history:
                w.writerow([g, val])

        # print summary
        print("\n=== OPTIMIZATION SUMMARY ===")
        print(f"Baseline fuel: {baseline_fuel:.3f} kg")
        print(f"Initial best (seeded pop) fuel: {initial_best_fuel:.3f} kg")
        print(f"Optimized best fuel: {best_fuel:.3f} kg")
        print(f"Fuel saved: {final_saved_pct:.2f}%")
        print(f"Baseline time: {baseline_time:.3f} h")
        print(f"Optimized time: {best_eval['total_time_h']:.3f} h")
        print(f"Optimized CO2: {best_eval['total_co2_kg']:.3f} kg")

        print("\nOptimized waypoints (in order):")
        print(" -> ".join([f"({round(p[0],5)},{round(p[1],5)})" for p in pts]))

        print(f"\nEval cache hits: {eval_cache_hits}, misses: {eval_cache_misses}")
        return {
            "baseline_eval": baseline_eval,
            "best_eval": best_eval,
            "best_waypoints": best_indiv,
            "history": history
        }

    # ---------- CLI ----------
    if __name__ == "__main__":
        print("=== IMPROVED GA ROUTE OPTIMIZER ===\n")

        vessel = get_vessel_params()
        print("Vessel params:", vessel)

        # input coords and waypoint count
        lat1 = float(input("Start latitude: "))
        lon1 = float(input("Start longitude: "))
        lat2 = float(input("End latitude: "))
        lon2 = float(input("End longitude: "))
        origin = (lat1, lon1)
        dest = (lat2, lon2)

        wp_count = int(input(f"Number of intermediate waypoints (1..{MAX_WAYPOINTS}) [default 4]: ") or 4)
        wp_count = clamp(wp_count, 1, MAX_WAYPOINTS)

        
        pop = int(input(f"Population size [{POPULATION_SIZE}]: ") or POPULATION_SIZE)
        gens = int(input(f"Generations [{NUM_GENERATIONS}]: ") or NUM_GENERATIONS)
        req_save = float(input(f"Stop when saving >= % (0 to disable) [{STOP_IF_SAVE_PCT}]: ") or STOP_IF_SAVE_PCT)

        result = run_ga(origin, dest, vessel, waypoint_count=wp_count, pop_size=pop, gens=gens, stop_save_pct=req_save)

        print("\nBest route saved: best_route.csv  (and best_history.csv)\n")
