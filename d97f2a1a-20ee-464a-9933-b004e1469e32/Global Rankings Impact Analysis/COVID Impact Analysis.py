import pandas as pd
import numpy as np

# ── Configuration ──────────────────────────────────────────────────────────────
CSV_PATH         = "./global_country_rankings_2000_2026.csv"
METRICS          = [
    "Happiness_Rank",
    "Life_Expectancy_Rank",
    "Human_Development_Rank",
    "Global_Peace_Rank",
    "Corruption_Perception_Rank",
]
BASELINE_YEAR    = 2019
PANDEMIC_YEARS   = [2020, 2021]
RECOVERY_YEARS   = [2022, 2023]
TREND_START      = 2017
TREND_END        = 2023
TOP_WORST_N      = 30
TOP_RESILIENT_N  = 20
BAR_N            = 20
LINE_N           = 10

# ── Load ───────────────────────────────────────────────────────────────────────
covid_df = pd.read_csv(CSV_PATH)

# Fix Global_Hunger_Rank placeholder '1' values
if "Global_Hunger_Rank" in covid_df.columns:
    n_ones = (covid_df["Global_Hunger_Rank"] == 1).sum()
    covid_df.loc[covid_df["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
    print(f"Replaced {n_ones} Global_Hunger_Rank '1' placeholder values with NaN")

# Replace rank 0 with NaN for all metrics (0 is not a valid rank)
for m in METRICS:
    covid_df.loc[covid_df[m] == 0, m] = np.nan

print(f"Shape: {covid_df.shape}  |  Countries: {covid_df['Country'].nunique()}")

# ── Build wide table: one row per country ─────────────────────────────────────
# Pivot to get year-metric values
pivot_all = covid_df.pivot_table(index=["Country", "Region", "Economic_Tier"],
                                  columns="Year", values=METRICS)
pivot_all.columns = [f"{m}_{y}" for m, y in pivot_all.columns]
pivot_all = pivot_all.reset_index()

# ── Compute pandemic_impact per metric ────────────────────────────────────────
# pandemic_impact = max(rank_2020, rank_2021) - rank_2019
# Positive = worsening (rank number increased = worse performance)
for m in METRICS:
    col_2019 = f"{m}_{BASELINE_YEAR}"
    col_2020 = f"{m}_2020"
    col_2021 = f"{m}_2021"
    col_2022 = f"{m}_2022"
    col_2023 = f"{m}_2023"
    col_impact = f"{m}_impact"
    col_recovery = f"{m}_recovery"

    # pandemic_impact
    if col_2020 in pivot_all.columns and col_2021 in pivot_all.columns:
        worst_pandemic = pivot_all[[col_2020, col_2021]].max(axis=1)
        pivot_all[col_impact] = worst_pandemic - pivot_all.get(col_2019, np.nan)
    
    # recovery = rank_2022 - rank_2019 (negative = recovered below baseline)
    if col_2022 in pivot_all.columns:
        pivot_all[col_recovery] = pivot_all.get(col_2022, np.nan) - pivot_all.get(col_2019, np.nan)

# ── Composite impact = mean across all 5 metrics ──────────────────────────────
impact_cols = [f"{m}_impact" for m in METRICS]
pivot_all["composite_impact"] = pivot_all[impact_cols].mean(axis=1)
pivot_all["composite_impact_abs"] = pivot_all["composite_impact"].abs()

# Drop countries missing baseline or both pandemic years
pivot_all = pivot_all.dropna(subset=["composite_impact"])

print(f"\nCountries with valid composite impact: {len(pivot_all)}")
print(f"\nComposite impact stats:\n{pivot_all['composite_impact'].describe()}")

# ── Top 30 most-worsened countries ────────────────────────────────────────────
covid_worst = pivot_all.nlargest(TOP_WORST_N, "composite_impact").reset_index(drop=True)
print(f"\nTop {TOP_WORST_N} most-worsened countries (composite impact):")
print(covid_worst[["Country", "Region", "Economic_Tier", "composite_impact"] + impact_cols].to_string(index=False))

# ── Top 20 most-resilient countries ───────────────────────────────────────────
# Smallest absolute composite impact (or negative = improved)
covid_resilient = pivot_all.nsmallest(TOP_RESILIENT_N, "composite_impact").reset_index(drop=True)
print(f"\nTop {TOP_RESILIENT_N} most-resilient countries (lowest/negative composite impact):")
print(covid_resilient[["Country", "Region", "Economic_Tier", "composite_impact"] + impact_cols].to_string(index=False))

# ── Economic Tier analysis ────────────────────────────────────────────────────
tier_labels = {1: "High Income", 2: "Upper-Mid", 3: "Lower-Mid", 4: "Low Income"}
pivot_all["Tier_Label"] = pivot_all["Economic_Tier"].map(tier_labels)
tier_impact = pivot_all.groupby("Tier_Label")["composite_impact"].agg(["mean", "median", "std", "count"]).sort_values("mean", ascending=False)
print(f"\nComposite impact by Economic Tier:\n{tier_impact}")

# ── Regional analysis ─────────────────────────────────────────────────────────
region_impact = pivot_all.groupby("Region")[["composite_impact"] + impact_cols].mean().sort_values("composite_impact", ascending=False)
print(f"\nComposite impact by Region:\n{region_impact.to_string()}")

# Save key variables for charts
print("\n✓ Analysis complete. Variables ready for charting.")
