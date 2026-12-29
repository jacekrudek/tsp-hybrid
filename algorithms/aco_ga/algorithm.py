"""Independent ant colony with genetic refinement of completed tours."""

from graph.distances import tour_length

from .evolution import breed


class RouteRefiningACO:
    def __init__(self, distances, population_size, params, rng):
        self.distances = distances
        self.size = population_size
        self.params = params
        self.rng = rng
        self.trails = [[0.1] * len(distances) for _ in distances]
        self.visibility = [[(1 / d) ** 2 if d else 0 for d in row] for row in distances]

    def tours(self):
        """All ants use the same pheromone levels for this iteration."""
        weights = [
            [trail * visibility for trail, visibility in zip(row, heuristic)]
            for row, heuristic in zip(self.trails, self.visibility)
        ]
        return [self._ant_tour(weights) for _ in range(self.size)]

    def _ant_tour(self, weights):
        remaining = list(range(len(weights)))
        route = [remaining.pop(self.rng.randrange(len(remaining)))]
        while len(remaining) > 1:
            scores = [weights[route[-1]][city] for city in remaining]
            if any(scores):
                city = self.rng.choices(remaining, weights=scores)[0]
            else:
                city = self.rng.choice(remaining)
            route.append(city)
            remaining.remove(city)
        return route + [remaining[0], route[0]]

    def refine(self, routes, lengths):
        """Keep the shortest N tours from N ants and N offspring."""
        candidates = list(zip(routes, lengths))
        for _ in routes:
            child = breed(routes, self.params, self.rng)
            candidates.append((child, tour_length(self.distances, child)))

        candidates.sort(key=lambda pair: pair[1])
        survivors = candidates[:self.size]
        return [route for route, _ in survivors], [length for _, length in survivors]

    def update(self, routes, lengths):
        """Only survivors of genetic selection reinforce the next colony."""
        for row in self.trails:
            for j in range(len(row)):
                row[j] *= self.params.retention
        for route, length in zip(routes, lengths):
            deposit = self.params.quantity / length
            for a, b in zip(route, route[1:]):
                self.trails[a][b] += deposit
                self.trails[b][a] += deposit
