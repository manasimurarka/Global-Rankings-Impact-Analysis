import pandas as pd
import numpy as np

# ── Parameters ──────────────────────────────────────────────────────────────
CSV_PATH    = "./global_country_rankings_2000_2026.csv"
REGION_FILTER = "Africa"
LATEST_YEAR = 2026
MIN_METRICS = 3
RANK_COLS = [
    "Happiness_Rank", "Global_Hunger_Rank", "Human_Development_Rank",
    "GDP_Per_Capita_Rank", "Life_Expectancy_Rank", "Corruption_Perception_Rank",
    "Democracy_Rank", "Gini_Rank", "Press_Freedom_Rank",
    "Global_Peace_Rank", "Environmental_Performance_Rank"
]

# ── Load & clean ─────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV_PATH)
# Replace Global_Hunger_Rank placeholder 1s with NaN
n_ones = (df_raw["Global_Hunger_Rank"] == 1).sum()
df_raw.loc[df_raw["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
print(f"Replaced {n_ones} Global_Hunger_Rank '1' placeholders with NaN")

# Filter to Africa
df = df_raw[df_raw["Region"] == REGION_FILTER].copy()
africa_countries = df["Country"].nunique()
print(f"\nAfrican countries found: {africa_countries}")
print(f"African rows: {len(df)}")
print(f"Years available: {sorted(df['Year'].unique())}")

# ── Compute improvement scores ────────────────────────────────────────────────
records = []
for country, grp in df.groupby("Country"):
    grp = grp.sort_values("Year")
    years_avail = grp["Year"].values
    n_years = len(years_avail)

    # baseline = earliest year, endpoint = LATEST_YEAR or last available
    baseline_year = years_avail[0]
    latest_year   = LATEST_YEAR if LATEST_YEAR in years_avail else years_avail[-1]

    baseline_row = grp[grp["Year"] == baseline_year].iloc[0]
    latest_row   = grp[grp["Year"] == latest_year].iloc[0]

    # Metadata
    region = baseline_row["Region"]
    tier   = baseline_row["Economic_Tier"]

    row_dict = {
        "Country": country,
        "Region": region,
        "Economic_Tier": tier,
        "baseline_year": baseline_year,
        "latest_year": latest_year,
        "n_years": n_years,
    }

    valid_improvements = []
    for col in RANK_COLS:
        b_val = baseline_row[col]
        l_val = latest_row[col]
        if pd.notna(b_val) and pd.notna(l_val):
            imp = float(b_val) - float(l_val)   # positive = improved (rank number fell)
            row_dict[f"imp_{col}"] = imp
            valid_improvements.append(imp)
        else:
            row_dict[f"imp_{col}"] = np.nan

    row_dict["n_valid_metrics"] = len(valid_improvements)
    row_dict["composite_score"] = np.mean(valid_improvements) if len(valid_improvements) >= MIN_METRICS else np.nan

    records.append(row_dict)

africa_improvement_df = pd.DataFrame(records)
print(f"\nAfrica improvement DataFrame shape: {africa_improvement_df.shape}")

# Filter to countries with enough valid metrics
africa_improvement_df = africa_improvement_df[
    africa_improvement_df["n_valid_metrics"] >= MIN_METRICS
].copy()
print(f"Countries with >= {MIN_METRICS} valid metrics: {len(africa_improvement_df)}")

# Sort by composite score descending
africa_composite = africa_improvement_df.sort_values("composite_score", ascending=False).reset_index(drop=True)

# ── Summary stats ─────────────────────────────────────────────────────────────
cs = africa_composite["composite_score"]
print(f"\nComposite score range: {cs.min():.2f} to {cs.max():.2f}")
print(f"Mean: {cs.mean():.2f}  |  Median: {cs.median():.2f}")

IMP_COLS = [f"imp_{c}" for c in RANK_COLS]

print("\n=== TOP 10 MOST IMPROVED ===")
print(africa_composite[["Country", "Economic_Tier", "composite_score", "n_valid_metrics"]].head(10).to_string(index=False))

print("\n=== BOTTOM 5 (DECLINED) ===")
print(africa_composite[["Country", "Economic_Tier", "composite_score", "n_valid_metrics"]].tail(5).to_string(index=False))

print("\n=== Economic Tier distribution ===")
print(africa_composite["Economic_Tier"].value_counts().sort_index())
