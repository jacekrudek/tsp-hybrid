import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from graph import distance_matrix, read_cities
from solver import solve
from ui.progress import iteration_table


ROOT = Path(__file__).resolve().parents[1]


class InterfaceTests(unittest.TestCase):
    def test_compare_and_single_mode(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 3)
        app.sidebar.selectbox[0].select("Ulysses 22").run()
        self.assertEqual([w.value for w in app.number_input[:2]], [20, 200])
        self.assertFalse(app.metric)  # Previous graph's results are hidden.
        app.sidebar.selectbox[2].select("GACO")
        app.number_input[1].set_value(1)
        app.number_input[2].set_value(1)
        app.sidebar.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 1)
        self.assertIn("GACO", app.metric[0].label)

    def test_chart_controls_preserve_results(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        results = app.session_state.report[1]
        app.radio[0].set_value("Population mean")
        app.main.selectbox[0].select(2).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.report[1], results)

    def test_iteration_table_contains_each_run(self):
        distances = distance_matrix(read_cities(b"0,0\n3,0\n0,4"))
        trials = [solve(distances, "GACO", 4, 3, seed) for seed in (15, 16)]
        table = iteration_table({"GACO": trials})
        self.assertEqual(table["Iteration"].tolist(), [1, 2, 3, 1, 2, 3])
        self.assertEqual(table["Seed"].tolist(), [15, 15, 15, 16, 16, 16])
        self.assertEqual(table["Best so far"].tolist(), [12] * 6)
