import pandas as pd

from src.queries import get_race_results

def classify_outcome(position, points):
    if pd.isna(position):
        return "Unclassified"
    elif position == 1:
        return "Winner"
    elif position <= 3:
        return "Podium"
    elif points > 0:
        return "Points finish"
    else:
        return "Non-points finish"


def classify_improvement(gained):
    if pd.isna(gained):
        return "Not comparable"
    elif gained >= 5:
        return "Major improvement"
    elif gained > 0:
        return "Improvement"
    elif gained == 0:
        return "Unchanged"
    elif gained > -5:
        return "Decline"
    else:
        return "Major decline"

def apply_business_logic(results):
    results = results.copy()

    results["outcome"] = results.apply(
        lambda row: classify_outcome(
            row["position"],
            row["points"]
        ),
        axis=1
    )

    results["improvement_category"] = (
        results["gained"].apply(classify_improvement)
    )

    return results

def driver_performance(results):
    statistics = (
        results.groupby("driver")
        .agg(
            entries=("driver", "size"),
            wins=("win", "sum"),
            podiums=("podium", "sum"),
            total_points=("points", "sum"),
            avg_finish=("position", "mean"),
            avg_gained=("gained", "mean"),
            classification_rate=("classified", "mean")
        )
        .reset_index()
    )

    statistics["win_rate"] = (
        statistics["wins"] /
        statistics["entries"] * 100
    )

    statistics["podium_rate"] = (
        statistics["podiums"] /
        statistics["entries"] * 100
    )

    statistics["classification_rate"] *= 100

    return statistics.sort_values(
        "podium_rate",
        ascending=False
    )

def driver_improvement_rates(results, min_entries=1):
    valid = results[results["gained"].notna()].copy()

    valid["improved"] = valid["gained"] > 0

    statistics = (
        valid.groupby("driver")
        .agg(
            valid_entries=("gained", "count"),
            improvement_rate=("improved", "mean")
        )
        .reset_index()
    )

    statistics["improvement_rate"] *= 100

    statistics = statistics[
        statistics["valid_entries"] >= min_entries
    ]

    return statistics.sort_values(
        "improvement_rate",
        ascending=False
    )


def main():
    results = get_race_results()
    results = apply_business_logic(results)

    print("\nRace outcomes:")
    print(results["outcome"].value_counts())

    print("\nPosition improvement categories:")
    print(results["improvement_category"].value_counts())

    print("\nDriver performance:")
    print(driver_performance(results).head().round(2))

    print("\nDriver improvement rates:")
    print(
        driver_improvement_rates(
            results, min_entries=20
        ).head().round(2)
    )

    assert results["outcome"].notna().all()
    assert results["improvement_category"].notna().all()

    print("\nBusiness logic validation successful.")


if __name__ == "__main__":
    main()