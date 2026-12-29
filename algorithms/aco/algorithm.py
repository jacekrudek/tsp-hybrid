"""Ant colony state and pheromone updates."""

from .tour import build_tour


class AntColony:
    def __init__(self, distances, population_size, params, rng):
        self.size = population_size
        self.params = params
        self.rng = rng
        self.trails = [[0.1] * len(distances) for _ in distances]
        self.visibility = [[(1 / d) ** 2 if d else 0 for d in row] for row in distances]

    def weights(self):
        # Alpha is 1 and visibility already includes beta = 2.
        return [
            [trail * eta for trail, eta in zip(row, heuristic)]
            for row, heuristic in zip(self.trails, self.visibility)
        ]

    def tours(self):
        weights = self.weights()
        return [build_tour(weights, self.rng) for _ in range(self.size)]

    def update(self, routes, lengths):
        update_trails(self.trails, routes, lengths, self.params)


def update_trails(trails, routes, lengths, params):
    """Apply decay once per cycle, then reinforce both directions of each edge."""
    for row in trails:
        for j in range(len(row)):
            row[j] *= params.retention

    for route, length in zip(routes, lengths):
        deposit = params.quantity / length
        for i, j in zip(route, route[1:]):
            trails[i][j] += deposit
            trails[j][i] += deposit
