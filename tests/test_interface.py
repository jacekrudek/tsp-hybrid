import json
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from graph import distance_matrix, read_cities
from solver import solve
from ui.config import Experiment
from ui.progress import export_table, iteration_table


ROOT = Path(__file__).resolve().parents[1]


class InterfaceTests(unittest.TestCase):
    def test_compare_and_single_mode(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 4)
        self.assertEqual(set(app.session_state.report[1]), {"GA", "ACO", "GACO", "ACO-GA"})
        paper_methods = app.dataframe[-1].value["Algorithm"]
        self.assertEqual(set(paper_methods), {"GA", "ACO", "GACO"})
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
        app.sidebar.selectbox[2].select("ACO-GA")
        app.sidebar.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 1)
        self.assertIn("ACO-GA", app.metric[0].label)
        self.assertNotIn("Paper comparison", [tab.label for tab in app.tabs])

    def test_chart_controls_preserve_results(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        results = app.session_state.report[1]
        app.radio[0].set_value("Population mean")
        app.main.selectbox[0].select(2).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state.report[1], results)

    def test_chart_zoom_and_shared_iteration_tooltip(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        app.radio[0].set_value("Iteration best").run()
        chart = json.loads(app.get("arrow_vega_lite_chart")[0].proto.spec)
        zoom = next(p["select"] for p in chart["params"] if p.get("bind") == "scales")
        self.assertEqual(zoom["clear"], "dblclick")
        self.assertEqual(zoom["encodings"], ["x", "y"])

        cursor = next(p["select"] for p in chart["params"] if p["select"].get("nearest"))
        self.assertEqual(cursor["fields"], ["Iteration"])
        self.assertEqual(cursor["on"], "pointerover")
        rule = next(layer for layer in chart["layer"] if layer["mark"]["type"] == "rule")
        self.assertEqual(rule["transform"][0]["value"], "Iteration best")
        fields = [item["field"] for item in rule["encoding"]["tooltip"]]
        self.assertEqual(fields, ["Iteration", *app.session_state.report[1]])

    def test_iteration_table_contains_each_run(self):
        distances = distance_matrix(read_cities(b"0,0\n3,0\n0,4"))
        trials = [solve(distances, "GACO", 4, 3, seed) for seed in (15, 16)]
        table = iteration_table({"GACO": trials})
        self.assertEqual(table["Iteration"].tolist(), [1, 2, 3, 1, 2, 3])
        self.assertEqual(table["Seed"].tolist(), [15, 15, 15, 16, 16, 16])
        self.assertEqual(table["Best so far"].tolist(), [12] * 6)

    def test_export_distinguishes_hybrids_and_evaluation_counts(self):
        distances = distance_matrix(read_cities(b"0,0\n3,0\n0,4"))
        experiment = Experiment("triangle.csv", "Euclidean", "Compare all", 5, 1, 1, 7)
        results = {m: [solve(distances, m, 5, 1, 7)] for m in ("GACO", "ACO-GA")}
        export = export_table(iteration_table(results), experiment, 3)
        self.assertEqual(export["Algorithm"].tolist(), ["GACO", "ACO-GA"])
        self.assertEqual(export["Method"].nunique(), 2)
        self.assertEqual(export["Tours evaluated per iteration"].tolist(), [5, 10])
