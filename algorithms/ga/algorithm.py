"""Binary chromosomes, population initialization and tour decoding."""

from .evolution import evolve


class GeneticAlgorithm:
    def __init__(self, distances, population_size, params, rng):
        self.city_count = len(distances)
        self.population = create_population(self.city_count, population_size, rng)
        self.params = params
        self.rng = rng

    def tours(self):
        return [decode(chromosome, self.city_count) for chromosome in self.population]

    def update(self, routes, lengths):
        self.population = evolve(self.population, lengths, self.params, self.rng)


def create_population(city_count, size, rng):
    bits = city_count * (city_count - 1) // 2
    return [[rng.getrandbits(1) for _ in range(bits)] for _ in range(size)]


def group_counts(chromosome, city_count):
    """Count set bits in successive groups of n−1, n−2, ..., 1 bits."""
    offset = 0
    for width in range(city_count - 1, 0, -1):
        yield sum(chromosome[offset : offset + width])
        offset += width


def decode(chromosome, city_count):
    remaining = list(range(city_count))
    route = []
    for count in group_counts(chromosome, city_count):
        # One-based rank in the remaining cities. Zero selects the last.
        route.append(remaining.pop(count - 1))
    return route + [remaining[0], route[0]]
