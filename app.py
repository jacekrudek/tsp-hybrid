"""Local Streamlit interface for comparing TSP solvers."""

import streamlit as st

from solver import solve
from ui.config import METHODS, Experiment
from ui.controls import experiment_controls, load_graph
from ui.results import show_cities, show_results


def run_experiment(experiment: Experiment, distances):
    methods = METHODS if experiment.mode == "Compare all" else [experiment.mode]
    seeds = range(experiment.seed, experiment.seed + experiment.runs)
    return {
        method: [
            solve(distances, method, experiment.population, experiment.iterations, seed)
            for seed in seeds
        ]
        for method in methods
    }


def main():
    st.set_page_config(page_title="TSP comparison", page_icon=":material/route:", layout="wide")
    st.html("<style>.stMainBlockContainer {padding-top: 3rem}</style>")
    st.title("Travelling salesman")

    dataset, metric, cities, distances = load_graph()
    experiment, run = experiment_controls(dataset, metric, len(cities))
    settings = (experiment, tuple(cities.items()))
    if run or "report" not in st.session_state:
        with st.spinner("Computing tours…"):
            results = run_experiment(experiment, distances)
        st.session_state.report = (settings, results)

    previous, results = st.session_state.report
    if previous != settings:
        st.info("Select Run experiment to calculate results for these settings.")
        show_cities(cities, metric)
    else:
        show_results(experiment, cities, results)


if __name__ == "__main__":
    main()
