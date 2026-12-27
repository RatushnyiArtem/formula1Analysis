import pandas as pd
import numpy as np

from src.queries import get_race_results


def get_valid_results(results):
    return results[
        (results["grid"] > 0) &
        (results["position"].notna())
    ].copy()


def descriptive_statistics(results):
    columns = [
        "grid",
        "position",
        "qualifying_position",
        "points",
        "gained",
        "fastest_lap_seconds"
    ]

    return results[columns].describe()


def position_correlations(results):
    valid = get_valid_results(results)

    pearson = valid["grid"].corr(valid["position"])

    spearman = valid["grid"].rank().corr(
        valid["position"].rank()
    )

    qualifying = valid["qualifying_position"].rank().corr(
        valid["position"].rank()
    )

    return {
        "pearson": pearson,
        "spearman": spearman,
        "qualifying_spearman": qualifying
    }


def correlation_matrix(results):
    valid = get_valid_results(results)

    columns = ["grid", "position", "points"]

    matrix = valid[columns].to_numpy(dtype=float)

    correlations = np.corrcoef(
        matrix,
        rowvar=False
    )

    return pd.DataFrame(
        correlations,
        index=columns,
        columns=columns
    )

def driver_consistency(results, min_classified=20):
    statistics = (
        results.groupby("driver")
        .agg(
            race_entries=("driver", "size"),
            classified_results=("position", "count"),
            avg_finish=("position", "mean"),
            median_finish=("position", "median"),
            std_finish=("position", "std"),
            avg_gained=("gained", "mean"),
            classification_rate=("classified", "mean")
        )
        .reset_index()
    )

    statistics["classification_rate"] *= 100

    statistics = statistics[
        statistics["classified_results"] >= min_classified
    ]

    return statistics.sort_values("std_finish")


def constructor_consistency(results):
    statistics = (
        results.groupby("constructor")
        .agg(
            entries=("driver", "size"),
            classified_results=("position", "count"),
            avg_finish=("position", "mean"),
            std_finish=("position", "std"),
            avg_gained=("gained", "mean"),
            classification_rate=("classified", "mean")
        )
        .reset_index()
    )

    statistics["classification_rate"] *= 100

    return statistics.sort_values("std_finish")

def circuit_statistics(results):
    valid = get_valid_results(results)

    statistics = (
        valid.groupby("circuit")
        .agg(
            observations=("driver", "size"),
            avg_gained=("gained", "mean"),
            avg_absolute_change=(
                "gained", lambda x: x.abs().mean()
            ),
            std_gained=("gained", "std")
        )
        .reset_index()
    )

    return statistics.sort_values(
        "avg_absolute_change",
        ascending=False
    )


def season_correlations(results):
    valid = get_valid_results(results)

    correlations = []

    for year, df in valid.groupby("year"):
        correlation = df["grid"].corr(df["position"])

        correlations.append({
            "year": year,
            "pearson_correlation": correlation,
            "observations": len(df)
        })

    return pd.DataFrame(correlations)

def main():
    results = get_race_results()

    print("\nDescriptive statistics:")
    print(descriptive_statistics(results).round(2))

    print("\nPosition correlations:")
    print(position_correlations(results))

    print("\nCorrelation matrix:")
    print(correlation_matrix(results).round(3))

    print("\nDriver consistency:")
    print(driver_consistency(results).head().round(2))

    print("\nConstructor consistency:")
    print(constructor_consistency(results).round(2))

    print("\nCircuit statistics:")
    print(circuit_statistics(results).head().round(2))

    print("\nSeason correlations:")
    print(season_correlations(results).round(3))


if __name__ == "__main__":
    main()