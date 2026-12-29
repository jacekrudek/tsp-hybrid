"""Defaults for the paper's three methods and the separate ACO-GA experiment."""

from dataclasses import dataclass


# City count -> (population size, iterations)
PAPER_SIZES = {13: (10, 100), 16: (15, 150), 22: (20, 200), 25: (25, 250), 35: (50, 500)}


@dataclass(frozen=True)
class Parameters:
    crossover: float = 0.50
    mutation: float = 0.05
    retention: float = 0.5
    quantity: float = 1.0


def population_defaults(city_count):
    """Return population size and iterations for this graph size."""
    return PAPER_SIZES.get(city_count, (20, 200))


def paper_parameters(method, city_count):
    if method in ("GA", "ACO"):
        return Parameters()
    if method != "GACO":
        raise ValueError(f"Unknown method: {method}")
    if city_count == 25:
        return Parameters(crossover=0.90, mutation=0.10, retention=0.9, quantity=100)
    return Parameters(crossover=0.70, quantity=100)


def algorithm_parameters(method, city_count):
    if method == "ACO-GA":
        # Both probabilities apply per offspring, not per bit.
        return Parameters(crossover=0.90, mutation=0.20, retention=0.5, quantity=1)
    return paper_parameters(method, city_count)
