"""Available datasets, chart labels and experiment settings."""

from dataclasses import dataclass
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"
BENCHMARKS = {"Ulysses 16": "ulysses16.csv", "Ulysses 22": "ulysses22.csv"}
METHODS = {
    "ACO": "Ant colony",
    "GA": "Genetic",
    "GACO": "GA guides ants",
    "ACO-GA": "GA refines tours",
}
COLORS = {"ACO": "#365CCC", "GA": "#C45B21", "GACO": "#09816F", "ACO-GA": "#8D42BD"}
MEASURES = ["Best so far", "Iteration best", "Population mean"]


@dataclass(frozen=True)
class Experiment:
    dataset: str
    metric: str
    mode: str
    population: int
    iterations: int
    runs: int
    seed: int
