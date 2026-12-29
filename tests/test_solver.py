import random
import unittest
from pathlib import Path

from graph import GEO, distance_matrix, read_cities
from solver import Parameters, build_tour, choose_next, evolve, paper_parameters, solve, update_trails


ROOT = Path(__file__).resolve().parents[1]


class SolverTests(unittest.TestCase):
    def test_ga_decodes_shrinking_groups(self):
        # Groups 110, 00 and 1 choose the second, last and first remaining city.
        route = build_tour(4, random.Random(1), [1, 1, 0, 0, 0, 1])
        self.assertEqual(route, [1, 3, 0, 2, 1])

    def test_gaco_combines_first_group_and_ant_choices(self):
        weights = [[1, 2, 3, 4] for _ in range(4)]
        route = build_tour(4, random.Random(1), [0, 0, 0, 1, 0, 1], weights)
        self.assertEqual(route, [3, 2, 1, 0, 3])
        rng = random.Random(1)
        for count, expected in [(0, {0, 1, 2}), (1, {1}), (2, {1, 2})]:
            choices = {choose_next([0, 1, 2], [1, 3, 2], count, rng) for _ in range(100)}
            self.assertEqual(choices, expected)

    def test_elite_survives_mutation(self):
        population = [[0, 1, 0], [1, 1, 0]]
        params = Parameters(crossover=0, mutation=1)
        children = evolve(population, [5, 4], params, random.Random(1))
        self.assertEqual(children, [[1, 1, 0], [0, 0, 1]])
        self.assertEqual(population[1], [1, 1, 0])

    def test_pheromones_include_return_edge_and_decay(self):
        trails = [[0.1] * 4 for _ in range(4)]
        update_trails(trails, [[0, 1, 2, 3, 0]], [10], Parameters())
        self.assertAlmostEqual(trails[0][2], 0.05)
        self.assertAlmostEqual(trails[3][0], 0.15)
        self.assertEqual(trails[3][0], trails[0][3])

    def test_paper_presets(self):
        self.assertEqual(paper_parameters("GA", 25).crossover, 0.5)
        self.assertEqual(paper_parameters("ACO", 25).quantity, 1)
        self.assertEqual(paper_parameters("GACO", 25), Parameters(0.9, 0.1, 0.9, 100))
        self.assertEqual(paper_parameters("GACO", 22), Parameters(0.7, 0.05, 0.5, 100))

    def test_tours_history_and_reproducibility(self):
        cities = read_cities((ROOT / "data/ulysses22.csv").read_bytes())
        distances = distance_matrix(cities, GEO)
        for method in ("GA", "ACO", "GACO", "ACO-GA"):
            with self.subTest(method=method):
                result = solve(distances, method, 8, 12, seed=7)
                repeat = solve(distances, method, 8, 12, seed=7)
                self.assertEqual(result.history, repeat.history)
                self.assertEqual(result.route, repeat.route)
                self.assertEqual(result.route[0], result.route[-1])
                self.assertEqual(sorted(result.route[:-1]), list(range(22)))
                edges = zip(result.route, result.route[1:])
                self.assertEqual(result.length, sum(distances[i][j] for i, j in edges))
                self.assertEqual(len(result.history), 12)
                best = float("inf")
                for step in result.history:
                    best = min(best, step.iteration_best)
                    self.assertEqual(step.best_so_far, best)
                    self.assertGreaterEqual(step.population_mean, step.iteration_best)
