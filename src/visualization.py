from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from matplotlib.backends.backend_pdf import PdfPages

from src.analysis import (
    get_valid_results,
    correlation_matrix
)

from src.businessLogic import (
    apply_business_logic,
    driver_performance
)

from src.queries import get_race_results


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

sns.set_theme(style="whitegrid")


def plot_grid_vs_finish(results):
    valid = get_valid_results(results)

    fig, ax = plt.subplots(figsize=(9, 6))

    sns.scatterplot(
        data=valid,
        x="grid",
        y="position",
        alpha=0.3,
        ax=ax
    )

    ax.plot([1, 20], [1, 20], "--", color="red")

    ax.set_title("Starting Grid vs. Finishing Position")
    ax.set_xlabel("Starting Grid Position")
    ax.set_ylabel("Finishing Position")

    fig.tight_layout()

    return fig

def plot_driver_gains(results, min_entries=20):
    valid = get_valid_results(results)

    driver_gains = (
        valid.groupby("driver")["gained"]
        .agg(["mean", "count"])
        .reset_index()
    )

    driver_gains = (
        driver_gains[driver_gains["count"] >= min_entries]
        .sort_values("mean", ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 7))

    sns.barplot(
        data=driver_gains,
        x="mean",
        y="driver",
        color="steelblue",
        ax=ax
    )

    ax.axvline(0, color="black", linestyle="--")

    ax.set_title("Average Positions Gained by Driver")
    ax.set_xlabel("Average Positions Gained")
    ax.set_ylabel("Driver")

    fig.tight_layout()

    return fig

def plot_gained_distribution(results):
    valid = get_valid_results(results)

    fig, ax = plt.subplots(figsize=(9, 5))

    sns.histplot(
        data=valid,
        x="gained",
        discrete=True,
        color="steelblue",
        ax=ax
    )

    ax.axvline(0, color="red", linestyle="--")

    ax.set_title("Distribution of Positions Gained")
    ax.set_xlabel("Positions Gained")
    ax.set_ylabel("Frequency")

    fig.tight_layout()

    return fig


def plot_constructor_consistency(results):
    fig, ax = plt.subplots(figsize=(10, 7))

    sns.boxplot(
        data=results,
        x="position",
        y="constructor",
        color="steelblue",
        ax=ax
    )

    ax.set_title("Finishing Position by Constructor")
    ax.set_xlabel("Finishing Position")
    ax.set_ylabel("Constructor")

    fig.tight_layout()

    return fig


def plot_correlation_matrix(results):
    fig, ax = plt.subplots(figsize=(7, 5))

    sns.heatmap(
        correlation_matrix(results),
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        vmin=-1,
        vmax=1,
        ax=ax
    )

    ax.set_title("Performance Correlation Matrix")

    fig.tight_layout()

    return fig


def plot_season_trend(results, year=None, top_n=5):
    if year is None:
        year = results["year"].max()

    season_results = results[
        results["year"] == year
    ].copy()

    top_drivers = (
        season_results.groupby("driver")["points"]
        .sum()
        .nlargest(top_n)
        .index
    )

    trend = season_results[
        season_results["driver"].isin(top_drivers)
    ].sort_values(["driver", "round"]).copy()

    trend["cumulative_points"] = (
        trend.groupby("driver")["points"].cumsum()
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    sns.lineplot(
        data=trend,
        x="round",
        y="cumulative_points",
        hue="driver",
        marker="o",
        ax=ax
    )

    ax.set_title(f"Cumulative Grand Prix Points — {year}")
    ax.set_xlabel("Race Round")
    ax.set_ylabel("Cumulative Points")

    fig.tight_layout()

    return fig


def plot_podium_rate(results, min_entries=20, top_n=10):
    performance = driver_performance(results)

    performance = performance[
        performance["entries"] >= min_entries
    ].head(top_n)

    fig, ax = plt.subplots(figsize=(10, 6))

    sns.barplot(
        data=performance,
        x="podium_rate",
        y="driver",
        color="steelblue",
        ax=ax
    )

    ax.set_title(f"Top {top_n} Drivers by Podium Rate")
    ax.set_xlabel("Podium Rate (%)")
    ax.set_ylabel("Driver")
    ax.set_xlim(0, 100)

    fig.tight_layout()

    return fig


def plot_classification_rate(results):
    classification = pd.crosstab(
        results["year"],
        results["classified"],
        normalize="index"
    ) * 100

    classification = classification.reindex(
        columns=[1, 0],
        fill_value=0
    )

    classification.columns = [
        "Classified",
        "Unclassified"
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    classification.plot(
        kind="bar",
        stacked=True,
        color=["steelblue", "salmon"],
        ax=ax
    )

    ax.set_title("Race Classification Rate by Season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Percentage of Entries")
    ax.tick_params(axis="x", labelrotation=0)
    ax.legend()

    fig.tight_layout()

    return fig


def save_visualizations(results):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    plot_functions = {
        "01_grid_vs_finish": plot_grid_vs_finish,
        "02_driver_gains": plot_driver_gains,
        "03_gained_distribution": plot_gained_distribution,
        "04_constructor_consistency": plot_constructor_consistency,
        "05_correlation_matrix": plot_correlation_matrix,
        "06_season_trend": plot_season_trend,
        "07_podium_rate": plot_podium_rate,
        "08_classification_rate": plot_classification_rate
    }

    pdf_path = OUTPUT_DIR / "visualizations.pdf"

    with PdfPages(pdf_path) as pdf:
        for name, plot_function in plot_functions.items():
            fig = plot_function(results)

            pdf.savefig(fig)

            fig.savefig(
                OUTPUT_DIR / f"{name}.png",
                dpi=150,
                bbox_inches="tight"
            )

            plt.close(fig)

            print(f"Saved: {name}")

    print(f"\nPDF saved to: {pdf_path}")


def main():
    results = get_race_results()
    results = apply_business_logic(results)

    save_visualizations(results)


if __name__ == "__main__":
    main()