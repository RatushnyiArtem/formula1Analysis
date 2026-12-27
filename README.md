# Formula 1 Performance Analytics

## Project Overview

This project analyzes Formula 1 qualifying results, race performance,
driver consistency, and constructor performance during the 2022–2024
seasons.

The project integrates data cleaning, exploratory data analysis,
statistical analysis, relational databases, custom Python business
logic, data visualization, and an interactive Streamlit dashboard.

## Research Question

How is starting grid position associated with race finishing position,
and which Formula 1 drivers and constructors demonstrate the greatest
consistency and position improvement?

## Dataset

The project uses the Formula 1 World Championship (1950–2024)
dataset available on Kaggle.

Dataset link:
https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020

The analysis focuses on the 2022–2024 seasons and contains:

- 68 Grand Prix races
- 1,359 race entries
- 28 drivers
- 12 constructor identities
- 25 circuits

Sprint race results are excluded from the analysis.

### Data Preparation

Download the dataset from Kaggle and place the following CSV files
inside the `data/raw/` directory:

- results.csv
- races.csv
- drivers.csv
- constructors.csv
- qualifying.csv
- circuits.csv
- status.csv

Raw datasets, processed datasets and database files are not included
in the submission archive. They are generated or downloaded separately
to ensure compliance with the assignment submission requirements.

## Technologies Used

- Python
- Pandas
- NumPy
- SciPy
- SQLite
- Matplotlib
- Seaborn
- Streamlit
- Jupyter Notebook

## Project Structure

```text
project/
├── app.py
├── README.md
├── requirements.txt
├── database/
│   └── schema.sql
├── notebooks/
│   └── exploration.ipynb
└── src/
    ├── cleaning.py
    ├── database.py
    ├── queries.py
    ├── analysis.py
    ├── businessLogic.py
    └── visualization.py
```

The `data/`, `outputs/` and generated database files are used during
execution but are not included in the submission archive.

## File Descriptions

| File | Description |
|------|-------------|
| `src/cleaning.py` | Loads, filters, cleans and validates raw datasets. Performs feature engineering and exports processed CSV files. |
| `database/schema.sql` | Defines the relational database structure, including primary and foreign keys. |
| `src/database.py` | Creates the SQLite database, imports processed datasets and validates database integrity. |
| `src/queries.py` | Contains SQL queries, multi-table JOINs and aggregations for retrieving analytical data. |
| `src/analysis.py` | Performs descriptive statistics, correlation analysis, NumPy matrix operations and performance comparisons. |
| `src/businessLogic.py` | Implements custom classification rules for race outcomes and position improvements and calculates driver performance metrics. |
| `src/visualization.py` | Contains eight reusable Matplotlib and Seaborn visualizations and exports charts as PDF and PNG files. |
| `notebooks/exploration.ipynb` | Documents exploratory data analysis, cleaning decisions, statistical calculations and business logic experiments. |
| `app.py` | Implements the interactive Streamlit dashboard with season, driver and constructor filters. |
| `requirements.txt` | Lists the Python packages required to execute the project. |

## Installation

Python must be installed before running the project.

Open a terminal in the project root directory and install
the required dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Create the raw data directory if it does not exist:

```bash
mkdir -p data/raw
```

Download the required CSV files from Kaggle and place them
in this directory.

## Recommended Execution Order

All commands should be executed from the project root directory.

### Step 1: Data Cleaning

```bash
python3 -m src.cleaning
```

This script generates seven cleaned CSV files in `data/processed/`.

### Step 2: Database Initialization

```bash
python3 -m src.database
```

This script creates and populates the SQLite database at
`database/f1.db`.

### Step 3: SQL Queries

```bash
python3 -m src.queries
```

Executes analytical SQL queries using JOINs, grouping,
filtering and aggregation.

### Step 4: Statistical Analysis

```bash
python3 -m src.analysis
```

Performs descriptive statistics, Pearson and Spearman correlations,
NumPy matrix operations, and driver and constructor comparisons.

### Step 5: Custom Business Logic

```bash
python3 -m src.businessLogic
```

Classifies race outcomes, position improvements and evaluates
driver performance metrics.

### Step 6: Data Visualization

```bash
python3 -m src.visualization
```

Generates eight visualizations and saves them in the `outputs/`
directory as individual PNG images and a combined PDF document.

### Step 7: Launch the Streamlit Dashboard

```bash
python3 -m streamlit run app.py
```

The application can be accessed through a web browser at:

http://localhost:8501

Steps 3–6 are optional for launching the dashboard because their
functions are imported directly by the application. However,
executing them separately allows users to inspect and verify
the individual project components.

## Exploratory Data Analysis

The `exploration.ipynb` notebook demonstrates the data exploration
and analysis process.

To open the notebook, install JupyterLab if necessary:

```bash
python3 -m pip install jupyterlab
python3 -m jupyterlab
```

Open `notebooks/exploration.ipynb` after initializing the SQLite
database.

## Dashboard Features

The Streamlit dashboard contains three main sections:

- Overview
- Driver Analysis
- Constructor Analysis

Users can interactively filter data by:

- Season
- Driver
- Constructor
- Minimum number of race observations

The dashboard dynamically updates statistical indicators,
performance tables and visualizations based on the selected filters.

## Visualizations

The project includes eight visualizations:

1. Starting grid versus finishing position scatter plot.
2. Average positions gained by driver bar chart.
3. Distribution of positions gained histogram.
4. Constructor finishing position box plot.
5. Performance correlation heatmap.
6. Cumulative Grand Prix points line chart.
7. Driver podium rate bar chart.
8. Seasonal classification rate stacked bar chart.

## Key Findings

- Starting grid and finishing position demonstrate a strong
  positive association, with a Pearson correlation of approximately
  0.727.
- Charles Leclerc demonstrated the lowest finishing-position
  variability among drivers with at least 20 classified results.
- Max Verstappen achieved an average classified finishing
  position of approximately 2.35.
- Red Bull achieved the best average classified finishing position
  among constructors during the selected period.
- The classification rate increased from approximately 85.5% in
  2022 to 90.0% in 2024.

## Limitations

- Statistical associations do not establish causality.
- Special starting grid values and missing finishing positions
  are excluded from grid-to-finish comparisons.
- Circuit comparisons contain different numbers of observations.
- Constructor identities follow the original dataset, including
  name changes and rebranding.
- Sprint race results are excluded, so calculated points do not
  represent complete championship standings.

## Conclusion

The project demonstrates how Python, SQL, statistical methods,
and interactive visualization can be integrated into a reproducible
data analytics workflow to investigate Formula 1 race performance.