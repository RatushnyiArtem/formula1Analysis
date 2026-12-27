from contextlib import closing

import pandas as pd

from src.database import get_connection


def run_query(query, params=()):
    with closing(get_connection()) as connection:
        return pd.read_sql_query(
            query,
            connection,
            params=params
        )


def get_race_results(start_year=2022, end_year=2024):
    query = """
        SELECT
            r.year,
            r.round,
            r.date,
            r.name AS race,
            ci.name AS circuit,
            d.driverId,
            d.forename || ' ' || d.surname AS driver,
            c.constructorId,
            c.name AS constructor,
            res.grid,
            res.position,
            q.position AS qualifying_position,
            res.points,
            res.gained,
            res.laps,
            res.fastest_lap_seconds,
            res.race_time_seconds,
            res.podium,
            res.win,
            res.classified,
            s.status
        FROM results AS res
        JOIN races AS r
            ON res.raceId = r.raceId
        JOIN drivers AS d
            ON res.driverId = d.driverId
        JOIN constructors AS c
            ON res.constructorId = c.constructorId
        JOIN circuits AS ci
            ON r.circuitId = ci.circuitId
        JOIN status AS s
            ON res.statusId = s.statusId
        LEFT JOIN qualifying AS q
            ON res.raceId = q.raceId
            AND res.driverId = q.driverId
            AND res.constructorId = q.constructorId
        WHERE r.year BETWEEN ? AND ?
        ORDER BY r.year, r.round, res.positionOrder
    """

    return run_query(query, (start_year, end_year))


def get_driver_statistics(start_year=2022, end_year=2024):
    query = """
        SELECT
            d.driverId,
            d.forename || ' ' || d.surname AS driver,
            COUNT(*) AS race_entries,
            SUM(res.points) AS total_points,
            SUM(res.win) AS wins,
            SUM(res.podium) AS podiums,
            ROUND(AVG(NULLIF(res.grid, 0)), 2) AS avg_grid,
            ROUND(AVG(res.position), 2) AS avg_finish,
            ROUND(AVG(res.gained), 2) AS avg_gained,
            ROUND(AVG(res.classified) * 100, 2)
                AS classification_rate
        FROM results AS res
        JOIN drivers AS d
            ON res.driverId = d.driverId
        JOIN races AS r
            ON res.raceId = r.raceId
        WHERE r.year BETWEEN ? AND ?
        GROUP BY d.driverId, d.forename, d.surname
        ORDER BY total_points DESC
    """

    return run_query(query, (start_year, end_year))


def get_constructor_statistics(start_year=2022, end_year=2024):
    query = """
        SELECT
            c.constructorId,
            c.name AS constructor,
            COUNT(DISTINCT res.raceId) AS races,
            COUNT(*) AS driver_entries,
            SUM(res.points) AS total_points,
            SUM(res.win) AS wins,
            SUM(res.podium) AS podiums,
            ROUND(AVG(res.position), 2) AS avg_finish,
            ROUND(AVG(res.gained), 2) AS avg_gained,
            ROUND(AVG(res.classified) * 100, 2)
                AS classification_rate
        FROM results AS res
        JOIN constructors AS c
            ON res.constructorId = c.constructorId
        JOIN races AS r
            ON res.raceId = r.raceId
        WHERE r.year BETWEEN ? AND ?
        GROUP BY c.constructorId, c.name
        ORDER BY total_points DESC
    """

    return run_query(query, (start_year, end_year))

def get_season_statistics():
    query = """
        SELECT
            r.year,
            COUNT(DISTINCT r.raceId) AS total_races,
            COUNT(DISTINCT res.driverId) AS total_drivers,
            COUNT(DISTINCT res.constructorId) AS total_constructors,
            COUNT(*) AS total_entries,
            SUM(res.classified) AS classified_entries,
            COUNT(*) - SUM(res.classified)
                AS unclassified_entries,
            ROUND(AVG(res.classified) * 100, 2)
                AS classification_rate
        FROM results AS res
        JOIN races AS r
            ON res.raceId = r.raceId
        GROUP BY r.year
        ORDER BY r.year
    """

    return run_query(query)


if __name__ == "__main__":
    print("\nRace results:")
    print(get_race_results().head())

    print("\nDriver statistics:")
    print(get_driver_statistics().head())

    print("\nConstructor statistics:")
    print(get_constructor_statistics().head())

    print("\nSeason statistics:")
    print(get_season_statistics())