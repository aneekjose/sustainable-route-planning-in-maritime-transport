# ga_route_optimizer.py
import random
import csv
import time
from typing import List, Tuple, Dict

from fuel_model import evaluate_full_route, get_vessel_params
from route_loader import load_route, get_route_file

POPULATION_SIZE = 80
NUM_GENERATIONS = 200
ELITISM_K = 6
TOURNAMENT_K = 3
CROSSOVER_RATE = 0.85
BASE_MUTATION_RATE = 0.30
MIN_MUTATION_RATE = 0.05
WAYPOINT_JITTER_DEG = 0.15
STAGNATION_LIMIT = 30

fitness_cache: Dict[str, float] = {}

def route_key(route):
    return "|".join(f"{round(a,6)},{round(b,6)}" for a,b in route)

def fitness_of_route(route, vessel):
    key = route_key(route)
    if key in fitness_cache:
        return fitness_cache[key]

    res = evaluate_full_route(route, vessel)
    fuel = res["fuel"]
    fitness_cache[key] = fuel
    return fuel

def seed_population(baseline_route, pop_size):
    population = [baseline_route[:]]

    while len(population) < pop_size:
        new_route = [baseline_route[0]]

        for lat, lon in baseline_route[1:-1]:
            new_route.append(
                (
                    lat + random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG),
                    lon + random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
                )
            )

        new_route.append(baseline_route[-1])
        population.append(new_route)

    return population

def tournament_select(pop, fits, k=3):
    idx = random.sample(range(len(pop)), k)
    best = min(idx, key=lambda i: fits[i])
    return pop[best][:]

def crossover(route1, route2):
    if random.random() > CROSSOVER_RATE:
        return route1[:], route2[:]

    n = len(route1)

    if n <= 4:
        return route1[:], route2[:]

    pt = random.randint(2, n - 3)

    child1 = route1[:pt] + route2[pt:]
    child2 = route2[:pt] + route1[pt:]

    return child1, child2

def mutate(route, mutation_rate):
    out = [route[0]]

    for lat, lon in route[1:-1]:
        if random.random() < mutation_rate:
            lat += random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)
            lon += random.uniform(-WAYPOINT_JITTER_DEG, WAYPOINT_JITTER_DEG)

        out.append((lat, lon))

    out.append(route[-1])
    return out

def run_ga(baseline_route, vessel,
           pop_size=POPULATION_SIZE,
           gens=NUM_GENERATIONS):

    baseline_eval = evaluate_full_route(
        baseline_route,
        vessel
    )

    baseline_fuel = baseline_eval["fuel"]

    print(f"Baseline Fuel : {baseline_fuel:.2f} kg")

    population = seed_population(
        baseline_route,
        pop_size
    )

    fitnesses = [
        fitness_of_route(r, vessel)
        for r in population
    ]

    best_idx = min(
        range(len(fitnesses)),
        key=lambda i: fitnesses[i]
    )

    best_route = population[best_idx]
    best_fuel = fitnesses[best_idx]

    history = []
    stagnation = 0

    start = time.time()

    for gen in range(gens):

        ranked = sorted(
            range(len(population)),
            key=lambda i: fitnesses[i]
        )

        new_pop = [
            population[i][:]
            for i in ranked[:ELITISM_K]
        ]

        mutation_rate = max(
            MIN_MUTATION_RATE,
            BASE_MUTATION_RATE * (1 - gen / gens)
        )

        while len(new_pop) < pop_size:

            p1 = tournament_select(
                population,
                fitnesses,
                TOURNAMENT_K
            )

            p2 = tournament_select(
                population,
                fitnesses,
                TOURNAMENT_K
            )

            c1, c2 = crossover(p1, p2)

            c1 = mutate(c1, mutation_rate)
            c2 = mutate(c2, mutation_rate)

            new_pop.append(c1)

            if len(new_pop) < pop_size:
                new_pop.append(c2)

        population = new_pop

        fitnesses = [
            fitness_of_route(r, vessel)
            for r in population
        ]

        gen_best_idx = min(
            range(len(fitnesses)),
            key=lambda i: fitnesses[i]
        )

        gen_best_fuel = fitnesses[gen_best_idx]

        if gen_best_fuel < best_fuel:
            best_fuel = gen_best_fuel
            best_route = population[gen_best_idx]
            stagnation = 0
            print(f"[Gen {gen}] Best Fuel = {best_fuel:.2f}")
        else:
            stagnation += 1

        history.append((gen, best_fuel))

        if stagnation >= STAGNATION_LIMIT:
            print("Early stopping")
            break

    best_eval = evaluate_full_route(
        best_route,
        vessel
    )

    with open("best_route.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lat", "lon"])
        for lat, lon in best_route:
            w.writerow([lat, lon])

    with open("best_history.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["generation", "fuel"])
        w.writerows(history)

    print("\nOptimization Complete")
    print("Fuel:", best_eval["fuel"])
    print("CO2 :", best_eval["co2"])
    print("Time:", best_eval["time"])
    print("Distance:", best_eval["distance"])

    print("Elapsed:", round(time.time()-start,2), "sec")

    return best_route, best_eval

if __name__ == "__main__":

    vessel = get_vessel_params()

    print("\\nAvailable Ports")
    print("Kochi")
    print("Dubai")
    print("Mumbai")
    print("Singapore")
    print("Colombo")

    start_port = input("\\nStart Port: ").strip()
    end_port = input("Destination Port: ").strip()

    route_file = get_route_file(
        start_port,
        end_port
    )

    if route_file is None:
        raise ValueError(
            f"Route not found: {start_port} -> {end_port}"
        )

    baseline_route = load_route(route_file)

    pop = int(input(f"Population Size [{POPULATION_SIZE}]: ") or POPULATION_SIZE)
    gens = int(input(f"Generations [{NUM_GENERATIONS}]: ") or NUM_GENERATIONS)

    run_ga(
        baseline_route,
        vessel,
        pop_size=pop,
        gens=gens
    )
