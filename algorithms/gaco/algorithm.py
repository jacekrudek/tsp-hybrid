from ..aco.algorithm import AntColony
from ..ga.algorithm import GeneticAlgorithm
from .tour import build_tour


class GeneticAntColony:
    """Pair each ant with a chromosome and update both from the same tours."""

    def __init__(self, distances, population_size, params, rng):
        self.genetic = GeneticAlgorithm(distances, population_size, params, rng)
        self.colony = AntColony(distances, population_size, params, rng)
        self.rng = rng

    def tours(self):
        weights = self.colony.weights()
        return [build_tour(genes, weights, self.rng) for genes in self.genetic.population]

    def update(self, routes, lengths):
        self.colony.update(routes, lengths)
        self.genetic.update(routes, lengths)
