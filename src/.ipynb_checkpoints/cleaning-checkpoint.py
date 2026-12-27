from pathlib import Path

import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

results = pd.read_csv(
    RAW_DIR / "results.csv",
    na_values=[r"\N"]
)

print(results.head())
print(results.shape)
results.info()
print(results.isna().sum())
print(results.duplicated().sum())