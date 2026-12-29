from typing import NamedTuple


class Iteration(NamedTuple):
    best_so_far: float
    iteration_best: float
    population_mean: float
