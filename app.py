import streamlit as st
import matplotlib.pyplot as plt

from src.queries import get_race_results

from src.analysis import (
    get_valid_results,
    position_correlations
)

from src.businessLogic import (
    apply_business_logic,
    driver_performance
)

from src.visualization import (
    plot_grid_vs_finish,
    plot_driver_gains,
    plot_gained_distribution,
    plot_constructor_consistency,
    plot_correlation_matrix,
    plot_season_trend,
    plot_podium_rate,
    plot_classification_rate
)

st.set_page_config(
    page_title="F1 Performance Analytics",
    page_icon="🏎️",
    layout="wide"
)

st.title("Formula 1 Performance Analytics")

st.markdown(
    "Analysis of qualifying, race performance "
    "and constructor consistency — 2022–2024."
)

@st.cache_data
def load_data():
    results = get_race_results()
    return apply_business_logic(results)


results = load_data()

st.sidebar.header("Filters")

years = sorted(results["year"].unique())

selected_years = st.sidebar.multiselect(
    "Seasons",
    options=years,
    default=years
)

selected_drivers = st.sidebar.multiselect(
    "Drivers (empty = all)",
    options=sorted(results["driver"].unique())
)

selected_constructors = st.sidebar.multiselect(
    "Constructors (empty = all)",
    options=sorted(results["constructor"].unique())
)

min_entries = st.sidebar.slider(
    "Minimum race observations",
    min_value=1,
    max_value=30,
    value=5
)

filtered = results[
    results["year"].isin(selected_years)
].copy()

if selected_drivers:
    filtered = filtered[
        filtered["driver"].isin(selected_drivers)
    ]

if selected_constructors:
    filtered = filtered[
        filtered["constructor"].isin(selected_constructors)
    ]

if filtered.empty:
    st.warning("No results match the selected filters.")
    st.stop()

valid = get_valid_results(filtered)


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Grand Prix races",
    filtered[["year", "round"]].drop_duplicates().shape[0]
)

col2.metric(
    "Race entries",
    len(filtered)
)

col3.metric(
    "Drivers",
    filtered["driver"].nunique()
)

col4.metric(
    "Classification rate",
    f'{filtered["classified"].mean() * 100:.1f}%'
)

def display_plot(fig):
    st.pyplot(fig)
    plt.close(fig)


overview, drivers_tab, constructors_tab = st.tabs([
    "Overview",
    "Driver Analysis",
    "Constructor Analysis"
])


with overview:
    st.header("Race Performance Overview")

    if len(valid) >= 2:
        correlations = position_correlations(filtered)

        c1, c2 = st.columns(2)

        c1.metric(
            "Pearson correlation",
            f'{correlations["pearson"]:.3f}'
        )

        c2.metric(
            "Spearman correlation",
            f'{correlations["spearman"]:.3f}'
        )

        left, right = st.columns(2)

        with left:
            display_plot(plot_grid_vs_finish(filtered))

        with right:
            display_plot(plot_gained_distribution(filtered))

        display_plot(plot_correlation_matrix(filtered))

    else:
        st.info("Insufficient comparable race results.")

    display_plot(plot_classification_rate(filtered))


with drivers_tab:
    st.header("Driver Performance")

    performance = driver_performance(filtered)

    st.dataframe(
        performance.round(2),
        hide_index=True
    )

    left, right = st.columns(2)

    with left:
        eligible = valid.groupby("driver").size()

        if (eligible >= min_entries).any():
            display_plot(
                plot_driver_gains(filtered, min_entries)
            )
        else:
            st.info("Not enough comparable race results.")

    with right:
        if (performance["entries"] >= min_entries).any():
            display_plot(
                plot_podium_rate(filtered, min_entries)
            )
        else:
            st.info("Lower the minimum observations filter.")

    trend_year = st.selectbox(
        "Season for performance trend",
        options=sorted(filtered["year"].unique(), reverse=True)
    )

    display_plot(
        plot_season_trend(filtered, year=trend_year)
    )


with constructors_tab:
    st.header("Constructor Performance")

    if filtered["position"].notna().any():
        display_plot(
            plot_constructor_consistency(filtered)
        )
    else:
        st.info("No classified finishing positions available.")

    constructor_summary = (
        filtered.groupby("constructor")
        .agg(
            entries=("driver", "size"),
            points=("points", "sum"),
            wins=("win", "sum"),
            podiums=("podium", "sum"),
            avg_finish=("position", "mean")
        )
        .reset_index()
        .sort_values("points", ascending=False)
    )

    st.dataframe(
        constructor_summary.round(2),
        hide_index=True
    )

st.caption(
    "Source: Formula 1 historical dataset. "
    "Analysis excludes sprint race results."
)

