"""Build, plot and export per-iteration results."""

import altair as alt
import pandas as pd
import streamlit as st

from .config import COLORS, MEASURES, METHODS


def iteration_table(results):
    rows = []
    for method, trials in results.items():
        for run, trial in enumerate(trials, 1):
            for i, step in enumerate(trial.history, 1):
                rows.append((method, run, trial.seed, i, *step, trial.seconds))
    columns = ["Algorithm", "Run", "Seed", "Iteration", *MEASURES, "Run seconds"]
    return pd.DataFrame(rows, columns=columns)


def _series_colors(methods):
    return alt.Color(
        "Algorithm:N",
        scale=alt.Scale(domain=methods, range=[COLORS[m] for m in methods]),
        legend=alt.Legend(title=None, orient="top", symbolStrokeWidth=4, labelFontSize=13),
    )


def _iteration_cursor(base, measure, methods, cursor):
    # One row per iteration gives the entire vertical strip a shared tooltip.
    values = base.transform_pivot("Algorithm", value=measure, groupby=["Iteration"])
    return values.mark_rule(color="#778899", strokeWidth=1.5, clip=True).encode(
        opacity=alt.condition(cursor, alt.value(1), alt.value(0)),
        tooltip=[
            alt.Tooltip("Iteration:Q", format="d"),
            *[alt.Tooltip(f"{method}:Q", format=",.2f") for method in methods],
        ],
    ).add_params(cursor)


def _chart(history, measure, methods):
    selection = alt.selection_point(fields=["Algorithm"], bind="legend", toggle=True)
    zoom = alt.selection_interval(bind="scales", encodings=["x", "y"], clear="dblclick")
    cursor = alt.selection_point(
        fields=["Iteration"], nearest=True, on="pointerover", clear="pointerout", empty=False,
    )
    base = alt.Chart(history).encode(
        x=alt.X(
            "Iteration:Q",
            axis=alt.Axis(tickMinStep=1, grid=False, tickCount=10, domain=True),
            scale=alt.Scale(zero=False, nice=False),
        ),
    )
    series = base.transform_filter(selection).encode(
        y=alt.Y(f"{measure}:Q", title="Tour length", scale=alt.Scale(zero=False)),
        color=_series_colors(methods),
    )
    lines = series.mark_line(
        strokeWidth=2.5, clip=True,
        interpolate="step-after" if measure == MEASURES[0] else "linear",
    ).add_params(selection, zoom)
    points = series.mark_circle(size=60, clip=True)
    if history["Iteration"].max() > 1:
        points = points.transform_filter(cursor)
    rule = _iteration_cursor(base, measure, methods, cursor)
    return (lines + points + rule).properties(height=400)


def show_chart(history, runs):
    left, right = st.columns([3, 1])
    measure = left.radio("Distance by iteration", MEASURES, horizontal=True)
    if runs > 1:
        selected = right.selectbox(
            "Runs to display", range(runs + 1),
            format_func=lambda r: f"Run {r}" if r else "Mean of all runs",
        )
        if selected:
            history = history[history["Run"] == selected]
        else:
            grouped = history.groupby(["Algorithm", "Iteration"], as_index=False, sort=False)
            history = grouped[MEASURES].mean()

    methods = list(history["Algorithm"].unique())
    st.altair_chart(_chart(history, measure, methods), width="stretch")
    st.caption("Hover anywhere to read values. Scroll to zoom, drag to pan and double-click to reset.")
    if len(methods) > 1:
        st.caption("Click the legend to focus on one or more algorithms. Click again to clear the selection.")


def export_table(history, experiment, city_count):
    export = history.assign(
        Dataset=experiment.dataset, Distance=experiment.metric,
        Cities=city_count, Population=experiment.population,
        Method=history["Algorithm"].map(METHODS),
    )
    export["Tours evaluated per iteration"] = experiment.population
    export.loc[export["Algorithm"] == "ACO-GA", "Tours evaluated per iteration"] *= 2
    return export


def show_progress(experiment, city_count, results):
    history = iteration_table(results)
    if "ACO-GA" in results:
        size = experiment.population
        st.caption(
            f"ACO-GA evaluates {size} ant tours and {size} offspring per iteration. "
            f"Statistics use the best {size} tours. Other methods evaluate {size} tours."
        )
    show_chart(history, experiment.runs)
    export = export_table(history, experiment, city_count)
    st.download_button(
        "Download iterations", export.to_csv(index=False), "iterations.csv",
        "text/csv", icon=":material/download:", on_click="ignore",
    )
