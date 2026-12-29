"""Sidebar controls for graph input and solver settings."""

import streamlit as st

from algorithms.presets import population_defaults
from graph import EUCLIDEAN, GEO, UNROUNDED, distance_matrix, read_cities

from .config import BENCHMARKS, DATA, METHODS, Experiment


def _select_file():
    dataset = st.selectbox("Graph", [*BENCHMARKS, "Upload CSV"])
    if dataset in BENCHMARKS:
        return dataset, (DATA / BENCHMARKS[dataset]).read_bytes(), [GEO, UNROUNDED]

    file = st.file_uploader("City coordinates", type="csv")
    st.caption("Use x,y or city,x,y with an optional header.")
    if file is None:
        return dataset, None, [EUCLIDEAN, GEO, UNROUNDED]
    return file.name, file.getvalue(), [EUCLIDEAN, GEO, UNROUNDED]


def load_graph():
    with st.sidebar:
        st.header("Experiment")
        dataset, data, metrics = _select_file()
        metric = st.selectbox("Distance", metrics)

    if data is None:
        st.write("Upload a CSV with one city per row. For example, try this Euclidean graph.")
        st.code("city,x,y\nA,0,0\nB,3,0\nC,3,4\nD,0,4", language="csv")
        st.stop()
    try:
        cities = read_cities(data)
        return dataset, metric, cities, distance_matrix(cities, metric)
    except ValueError as error:
        st.error(str(error))
        st.stop()


def _population_controls(city_count):
    size, cycles = population_defaults(city_count)
    left, right = st.columns(2)
    population = left.number_input(
        "Population", min_value=2, value=size,
        help="Number of ants or genetic individuals per iteration.",
    )
    iterations = right.number_input("Iterations", min_value=1, value=cycles)
    return population, iterations


def _run_controls(dataset):
    left, right = st.columns(2)
    runs = left.number_input("Runs", min_value=1, value=10 if dataset in BENCHMARKS else 1)
    seed = right.number_input(
        "First seed", min_value=0, value=42,
        help="Each new run adds one to the seed. All methods use the same seeds.",
    )
    return runs, seed


def experiment_controls(dataset, metric, city_count):
    with st.sidebar:
        mode = st.selectbox(
            "Algorithm", ["Compare all", *METHODS],
            format_func=lambda m: f"{m} · {METHODS[m]}" if m in METHODS else m,
            help="GACO evolves how ants choose cities. ACO-GA evolves complete tours built by ants.",
        )
        population, iterations = _population_controls(city_count)
        runs, seed = _run_controls(dataset)
        run = st.button("Run experiment", type="primary", width="stretch", icon=":material/play_arrow:")

    iteration_label = "iteration" if iterations == 1 else "iterations"
    run_label = "run" if runs == 1 else "runs"
    st.caption(
        f"{dataset}  ·  {city_count} cities  ·  {metric}  ·  "
        f"{iterations} {iteration_label}  ·  {runs} {run_label}"
    )
    return Experiment(dataset, metric, mode, population, iterations, runs, seed), run
