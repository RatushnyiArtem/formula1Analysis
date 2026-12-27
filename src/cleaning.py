from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

DATASET_NAMES = [
    "results",
    "races",
    "drivers",
    "constructors",
    "qualifying",
    "circuits",
    "status"
]


# load and filter datasets

def load_datasets():
    datasets = {}

    for name in DATASET_NAMES:
        datasets[name] = pd.read_csv(
            RAW_DIR / f"{name}.csv",
            na_values=[r"\N"]
        )

    return datasets


def filter_datasets(datasets, start_year=2022, end_year=2024):
    races = datasets["races"]

    datasets["races"] = races[
        races["year"].between(start_year, end_year)
    ].copy()

    race_ids = datasets["races"]["raceId"]

    for name in ["results", "qualifying"]:
        datasets[name] = datasets[name][
            datasets[name]["raceId"].isin(race_ids)
        ].copy()

    relationships = [
        ("drivers", "driverId", "results"),
        ("constructors", "constructorId", "results"),
        ("circuits", "circuitId", "races")
    ]

    for name, key, source in relationships:
        datasets[name] = datasets[name][
            datasets[name][key].isin(datasets[source][key])
        ].copy()

    return datasets


def clean_results(results):
    integer_columns = [
        "number",
        "position",
        "milliseconds",
        "fastestLap",
        "rank"
    ]

    results[integer_columns] = (
        results[integer_columns].astype("Int64")
    )

    results["fastest_lap_seconds"] = pd.to_timedelta(
        "00:" + results["fastestLapTime"],
        errors="coerce"
    ).dt.total_seconds()

    results["race_time_seconds"] = results["milliseconds"] / 1000

    results["gained"] = (
        results["grid"] - results["position"]
    ).where(
        (results["grid"] > 0) &
        (results["position"].notna())
    )

    results["podium"] = results["position"].le(3).fillna(False)
    results["win"] = results["position"].eq(1).fillna(False)
    results["classified"] = results["position"].notna()

    return results


def clean_qualifying(qualifying):
    for column in ["q1", "q2", "q3"]:
        qualifying[column + "_seconds"] = pd.to_timedelta(
            "00:" + qualifying[column],
            errors="coerce"
        ).dt.total_seconds()

    return qualifying


def convert_dates(datasets):
    datasets["races"]["date"] = pd.to_datetime(
        datasets["races"]["date"]
    )

    datasets["drivers"]["dob"] = pd.to_datetime(
        datasets["drivers"]["dob"]
    )

    return datasets


def validate_datasets(datasets):
    primary_keys = {
        "results": "resultId",
        "races": "raceId",
        "drivers": "driverId",
        "constructors": "constructorId",
        "qualifying": "qualifyId",
        "circuits": "circuitId",
        "status": "statusId"
    }

    for name, key in primary_keys.items():
        column = datasets[name][key]

        if column.duplicated().any() or column.isna().any():
            raise ValueError(f"Invalid primary key in {name}")

    relationships = [
        ("results", "races", "raceId"),
        ("results", "drivers", "driverId"),
        ("results", "constructors", "constructorId"),
        ("results", "status", "statusId"),
        ("qualifying", "races", "raceId"),
        ("qualifying", "drivers", "driverId"),
        ("qualifying", "constructors", "constructorId"),
        ("races", "circuits", "circuitId")
    ]

    for child, parent, key in relationships:
        invalid = ~datasets[child][key].isin(
            datasets[parent][key]
        )

        if invalid.any():
            raise ValueError(
                f"Invalid foreign key: {child}.{key}"
            )

    print("All datasets passed validation.")


def save_datasets(datasets):
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    for name, df in datasets.items():
        df.to_csv(
            PROCESSED_DIR / f"{name}.csv",
            index=False
        )

        print(f"Saved {name}: {df.shape}")

def main():
    datasets = load_datasets()
    datasets = filter_datasets(datasets)

    datasets["results"] = clean_results(datasets["results"])

    datasets["qualifying"] = clean_qualifying(
        datasets["qualifying"]
    )

    datasets = convert_dates(datasets)

    validate_datasets(datasets)
    save_datasets(datasets)


if __name__ == "__main__":
    main()