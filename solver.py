"""Shared TSP iteration loop and public solver operations."""

from math import fsum, inf
from random import Random
from time import perf_counter

from algorithms.aco.algorithm import AntColony, update_trails
from algorithms.aco.tour import build_tour as ant_tour
from algorithms.ga.algorithm import GeneticAlgorithm, decode
from algorithms.ga.evolution import evolve
from algorithms.gaco.algorithm import GeneticAntColony
from algorithms.gaco.tour import build_tour as hybrid_tour, choose_next
from algorithms.iteration import Iteration
from algorithms.presets import PAPER_SIZES, Parameters, paper_parameters
from algorithms.result import Result


__all__ = [
    "solve", "build_tour", "choose_next", "evolve", "update_trails",
    "PAPER_SIZES", "paper_parameters", "Parameters", "Iteration", "Result",
]

ALGORITHMS = {"ACO": AntColony, "GA": GeneticAlgorithm, "GACO": GeneticAntColony}


def tour_length(distances, route):
    return fsum(distances[i][j] for i, j in zip(route, route[1:]))


def solve(distances, method, population_size, iterations, seed):
    """Run one algorithm with the same evaluation budget and statistics as the others."""
    if population_size < 2 or iterations < 1:
        raise ValueError("Use at least two individuals and one iteration.")
    start = perf_counter()
    params = paper_parameters(method, len(distances))
    algorithm = ALGORITHMS[method](distances, population_size, params, Random(seed))
    best_length, best_route = inf, []
    history = []

    for iteration in range(iterations):
        routes = algorithm.tours()
        lengths = [tour_length(distances, route) for route in routes]
        shortest = min(lengths)
        if shortest < best_length:
            best_length = shortest
            best_route = routes[lengths.index(shortest)]
        history.append(Iteration(best_length, shortest, fsum(lengths) / population_size))
        if iteration + 1 < iterations:
            algorithm.update(routes, lengths)

    return Result(best_route, history, seed, perf_counter() - start)


def build_tour(n, rng, chromosome=None, weights=None):
    """Choose the tour builder from the supplied chromosome and transition weights."""
    if chromosome is None and weights is None:
        # With no guidance, the original helper starts randomly then takes the last city.
        remaining = list(range(n))
        start = remaining.pop(rng.randrange(n))
        return [start, *reversed(remaining), start]
    if chromosome is None:
        return ant_tour(weights, rng)
    if weights is None:
        return decode(chromosome, n)
    return hybrid_tour(chromosome, weights, rng)
