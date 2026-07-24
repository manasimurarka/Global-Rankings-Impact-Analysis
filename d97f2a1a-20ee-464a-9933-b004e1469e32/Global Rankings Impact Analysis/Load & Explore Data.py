import pandas as pd
import numpy as np

# --- Config ---
CSV_PATH = "./global_country_rankings_2000_2026.csv"
FOCUS_METRICS = [
    "GDP_Per_Capita_Rank",
    "Happiness_Rank",
    "Human_Development_Rank",
    "Corruption_Perception_Rank",
    "Democracy_Rank",
]
BASELINE_YEAR = 2007
CRISIS_YEARS = [2008, 2009]
RECOVERY_YEARS = [2010, 2012, 2014]

# --- Load ---
df = pd.read_csv(CSV_PATH)
print("Shape:", df.shape)
print("\nColumns:", df.columns.tolist())
print("\nYear range:", df["Year"].min(), "–", df["Year"].max())
print("\nUnique countries:", df["Country"].nunique())
print("\nDtypes:\n", df.dtypes)
print("\nSample rows:")
print(df[df["Year"] == 2007].head(5).to_string())
