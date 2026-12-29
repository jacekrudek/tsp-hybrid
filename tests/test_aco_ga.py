import unittest
from random import Random
from unittest.mock import Mock

from algorithms.aco_ga.algorithm import RouteRefiningACO
from algorithms.aco_ga.evolution import breed, invert_segment, order_crossover
from algorithms.presets import Parameters, algorithm_parameters
from graph import distance_matrix, read_cities
from solver import solve, tour_length


class RouteRefiningACOTests(unittest.TestCase):
    def setUp(self):
        self.distances = distance_matrix(read_cities(b"0,0\n3,0\n3,4\n0,4"))
        self.params = algorithm_parameters("ACO-GA", 4)

    def test_order_crossover_fills_cyclically(self):
        rng = Mock()
        rng.sample.return_value = [1, 3]
        child = order_crossover([0, 1, 2, 3, 4], [4, 3, 2, 1, 0], rng)
        self.assertEqual(child, [3, 1, 2, 0, 4])

    def test_mutation_reverses_only_selected_segment(self):
        rng = Mock()
        rng.sample.return_value = [1, 3]
        route = [0, 1, 2, 3, 4]
        invert_segment(route, rng)
        self.assertEqual(route, [0, 3, 2, 1, 4])

    def test_children_are_closed_permutations_and_parents_do_not_change(self):
        rng = Random(53)
        params = Parameters(crossover=1, mutation=1)
        for n in (3, 4, 5, 22):
            parents = [list(range(n)) + [0], list(reversed(range(n))) + [n - 1]]
            original = [route.copy() for route in parents]
            for _ in range(50):
                child = breed(parents, params, rng)
                self.assertEqual(child[0], child[-1])
                self.assertEqual(sorted(child[:-1]), list(range(n)))
            self.assertEqual(parents, original)

    def test_first_iteration_records_refined_routes(self):
        # With this seed both ants cross the rectangle. GA finds its perimeter.
        colony = RouteRefiningACO(self.distances, 2, self.params, Random(31))
        lengths = [tour_length(self.distances, route) for route in colony.tours()]
        self.assertEqual(lengths, [16, 18])
        result = solve(self.distances, "ACO-GA", 2, 1, seed=31)
        self.assertEqual(result.length, 14)
        self.assertEqual(result.history[0].population_mean, 15)

    def test_only_selected_tours_deposit_pheromones(self):
        colony = RouteRefiningACO(self.distances, 2, self.params, Random(31))
        routes = colony.tours()
        lengths = [tour_length(self.distances, route) for route in routes]
        survivors, scores = colony.refine(routes, lengths)
        self.assertEqual(scores, [14, 16])
        colony.update(survivors, scores)
        # Both ants originally used diagonal 0–2. Only the 16-unit survivor does.
        self.assertAlmostEqual(colony.trails[0][2], 0.05 + 1 / 16)
        self.assertAlmostEqual(colony.trails[0][1], 0.05 + 1 / 14 + 1 / 16)
        self.assertEqual(colony.trails[0][1], colony.trails[1][0])

    def test_odd_population_retains_best_ant_across_cycles(self):
        colony = RouteRefiningACO(self.distances, 5, self.params, Random(7))
        for _ in range(10):
            parents = colony.tours()
            lengths = [tour_length(self.distances, route) for route in parents]
            survivors, scores = colony.refine(parents, lengths)
            self.assertEqual(len(survivors), 5)
            self.assertLessEqual(min(scores), min(lengths))
            self.assertEqual(scores, [tour_length(self.distances, r) for r in survivors])
            colony.update(survivors, scores)
