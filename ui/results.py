"""Experiment summaries, best routes, city data and paper comparisons."""

from statistics import mean

import pandas as pd
import streamlit as st

from graph import EUCLIDEAN

from .config import METHODS
from .progress import show_progress


# Best and average tour length, Table 2 of Zukhri and Paputungan (2013).
REFERENCE = {
    "Ulysses 16": {"GA": (8765.38, 9603.45), "ACO": (7399.98, 7447.15), "GACO": (7445.15, 7499.86)},
    "Ulysses 22": {"GA": (10351.66, 10743.26), "ACO": (7604.30, 7639.82), "GACO": (7596.92, 7634.43)},
}


def _show_summary(results):
    st.subheader("Best tour length")
    summary = {}
    for column, (method, trials) in zip(st.columns(len(results)), results.items()):
        best = min(trial.length for trial in trials)
        average = mean(trial.length for trial in trials)
        seconds = mean(trial.seconds for trial in trials)
        summary[method] = best, average
        with column.container(border=True):
            st.metric(f"**{method}** · {METHODS[method]}", f"{best:,.2f}")
            st.caption(f"Mean best {average:,.2f}  ·  {seconds:.3f} s/run")
    return summary


def show_tours(cities, results):
    names = list(cities)
    for method, trials in results.items():
        trial = min(trials, key=lambda t: t.length)
        st.markdown(f"**{method}** · {trial.length:,.2f} · Iteration {trial.best_iteration} · Seed {trial.seed}")
        st.text(" → ".join(names[city] for city in trial.route))


def show_cities(cities, metric):
    axes = ["X", "Y"] if metric == EUCLIDEAN else ["Latitude (DDD.MM)", "Longitude (DDD.MM)"]
    table = pd.DataFrame(cities.values(), columns=axes)
    table.insert(0, "City", list(cities))
    st.dataframe(table, hide_index=True)


def show_comparison(dataset, summary):
    rows = []
    for method, (best, average) in summary.items():
        if method not in REFERENCE[dataset]:
            continue
        reference_best, reference_mean = REFERENCE[dataset][method]
        rows.append([method, best, reference_best, average, reference_mean])

    st.write(f"**{dataset}** · Table 2, Zukhri and Paputungan (2013)")
    table = pd.DataFrame(rows, columns=["Algorithm", "Best", "Paper best", "Mean", "Paper mean"])
    st.dataframe(table, hide_index=True)
    if "ACO-GA" in summary:
        st.caption("The paper did not evaluate ACO-GA. Its hybrid is GACO.")
    st.caption(
        "The paper used 10 runs. It reports decimal lengths without specifying its distance "
        "rounding or random seeds. Treat these figures as reference values."
    )


def show_results(experiment, cities, results):
    summary = _show_summary(results)
    labels = ["Progress", "Best tours", "City data"]
    compare = results.keys() & REFERENCE.get(experiment.dataset, {}).keys()
    if compare:
        labels.append("Paper comparison")
    tabs = st.tabs(labels)
    with tabs[0]:
        show_progress(experiment, len(cities), results)
    with tabs[1]:
        show_tours(cities, results)
    with tabs[2]:
        show_cities(cities, experiment.metric)
    if compare:
        with tabs[3]:
            show_comparison(experiment.dataset, summary)
