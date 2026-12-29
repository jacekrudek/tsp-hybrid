import unittest
from pathlib import Path

from graph import GEO, UNROUNDED, distance_matrix, read_cities


ROOT = Path(__file__).resolve().parents[1]


class GraphTests(unittest.TestCase):
    def test_coordinate_formats(self):
        basic = read_cities(b"# x,y\n0,0\n3,0\n0,4\n")
        named = read_cities(b"city;x;y\nA;0;0\nB;3;0\nC;0;4\n")
        self.assertEqual(list(basic), ["1", "2", "3"])
        self.assertEqual(list(named), ["A", "B", "C"])
        self.assertEqual(distance_matrix(basic), distance_matrix(named))
        self.assertEqual(distance_matrix(basic)[1][2], 5)

    def test_invalid_csv(self):
        for data in (b"", b"0,0\n1,2", b"0,0\n1,2\n0,0", b"1,2\n3,4\nNaN,5",
                     b"invalid", b"A,0,0\nA,1,1\nB,1,2"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                read_cities(data)

    def test_ulysses16_published_tour(self):
        cities = read_cities((ROOT / "data/ulysses16.csv").read_bytes())
        route = [1, 14, 13, 12, 7, 6, 15, 5, 11, 9, 10, 16, 3, 2, 4, 8, 1]
        for metric, expected in [(GEO, 6859), (UNROUNDED, 6850.955948)]:
            distances = distance_matrix(cities, metric)
            length = sum(distances[i - 1][j - 1] for i, j in zip(route, route[1:]))
            self.assertAlmostEqual(length, expected, places=5)
