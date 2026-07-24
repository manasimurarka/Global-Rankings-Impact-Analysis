
import pandas as pd
import numpy as np

# ── Configuration ──────────────────────────────────────────────────────────────
CSV_PATH = "./global_country_rankings_2000_2026.csv"
LATEST_YEAR = 2026
MIN_METRICS = 5   # require at least this many valid metrics for composite

RANK_COLS = [
    "Happiness_Rank",
    "Global_Hunger_Rank",
    "Human_Development_Rank",
    "GDP_Per_Capita_Rank",
    "Life_Expectancy_Rank",
    "Corruption_Perception_Rank",
    "Democracy_Rank",
    "Gini_Rank",
    "Press_Freedom_Rank",
    "Global_Peace_Rank",
    "Environmental_Performance_Rank",
]

META_COLS = ["Country", "Year", "Region", "Economic_Tier"]

TIER_LABELS = {1: "High Income (T1)", 2: "Upper-Mid (T2)", 3: "Lower-Mid (T3)", 4: "Low Income (T4)"}

# ── Load & clean ───────────────────────────────────────────────────────────────
df_raw = pd.read_csv(CSV_PATH)
print(f"Raw shape: {df_raw.shape}  |  Countries: {df_raw['Country'].nunique()}")

# Replace all Global_Hunger_Rank == 1 with NaN (placeholder values)
n_ones = (df_raw["Global_Hunger_Rank"] == 1).sum()
df_raw.loc[df_raw["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
print(f"Replaced {n_ones} Global_Hunger_Rank '1' placeholders with NaN")

df = df_raw.copy()

# ── Step 1: Compute improvement per metric per country ─────────────────────────
records = []
for country, grp in df.groupby("Country"):
    grp = grp.sort_values("Year")
    region = grp["Region"].iloc[0]
    tier   = grp["Economic_Tier"].iloc[0]
    years_avail = grp["Year"].tolist()
    n_years = len(years_avail)

    # Baseline = earliest year with any data
    baseline_year = grp["Year"].min()

    # Latest = 2026 if available, else latest available year
    latest_year = LATEST_YEAR if LATEST_YEAR in years_avail else grp["Year"].max()

    baseline_row = grp[grp["Year"] == baseline_year].iloc[0]
    latest_row   = grp[grp["Year"] == latest_year].iloc[0]

    row_dict = {
        "Country":       country,
        "Region":        region,
        "Economic_Tier": tier,
        "Baseline_Year": baseline_year,
        "Latest_Year":   latest_year,
        "N_Years":       n_years,
    }

    valid_improvements = []
    for col in RANK_COLS:
        b_val = baseline_row[col]
        l_val = latest_row[col]
        if pd.notna(b_val) and pd.notna(l_val):
            imp = b_val - l_val   # positive = improved (lower rank number = better)
            row_dict[f"{col}_improvement"] = imp
            valid_improvements.append(imp)
        else:
            row_dict[f"{col}_improvement"] = np.nan

    row_dict["n_valid_metrics"] = len(valid_improvements)
    row_dict["rank_improvement_count"] = sum(1 for v in valid_improvements if v > 0)
    row_dict["composite_improvement"] = np.mean(valid_improvements) if valid_improvements else np.nan

    records.append(row_dict)

improvement_df = pd.DataFrame(records)
print(f"\nImprovement DataFrame shape: {improvement_df.shape}")

# ── Step 2: Composite score — require MIN_METRICS valid metrics ────────────────
composite_df = improvement_df[improvement_df["n_valid_metrics"] >= MIN_METRICS].copy()
composite_df = composite_df.sort_values("composite_improvement", ascending=False).reset_index(drop=True)

print(f"Countries with >= {MIN_METRICS} valid metrics: {len(composite_df)}")
print(f"Composite score range: {composite_df['composite_improvement'].min():.2f} to {composite_df['composite_improvement'].max():.2f}")

# ── Step 3: Top 20 most improved & top 10 most declined ───────────────────────
top20_improved = composite_df.head(20).copy()
top10_declined = composite_df.tail(10).sort_values("composite_improvement").copy()

print(f"\nTop 20 most improved:")
imp_cols_display = [c for c in composite_df.columns if c.endswith("_improvement") and not c.startswith("composite") and not c.startswith("rank")]
disp = top20_improved[["Country", "Region", "Economic_Tier", "Baseline_Year", "composite_improvement", "rank_improvement_count", "n_valid_metrics"]].copy()
disp["Economic_Tier"] = disp["Economic_Tier"].map(TIER_LABELS)
print(disp.to_string(index=False))

print(f"\nTop 10 most declined:")
decl = top10_declined[["Country", "Region", "Economic_Tier", "Baseline_Year", "composite_improvement", "rank_improvement_count", "n_valid_metrics"]].copy()
decl["Economic_Tier"] = decl["Economic_Tier"].map(TIER_LABELS)
print(decl.to_string(index=False))

# ── Per-metric top 5 improvers ─────────────────────────────────────────────────
print("\n--- Per-Metric Top 5 Improvers ---")
for col in RANK_COLS:
    imp_col = f"{col}_improvement"
    if imp_col in improvement_df.columns:
        top5 = improvement_df[["Country", imp_col]].dropna().nlargest(5, imp_col)
        print(f"\n{col}:")
        for _, r in top5.iterrows():
            print(f"  {r['Country']:30s}  +{r[imp_col]:.1f}")
