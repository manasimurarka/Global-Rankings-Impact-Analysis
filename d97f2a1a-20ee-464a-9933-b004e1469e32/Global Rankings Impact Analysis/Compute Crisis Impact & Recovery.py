import pandas as pd
import numpy as np

# --- Config (duplicated from upstream for clarity) ---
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
TOP_N = 30

# --- Step 1: Pivot to wide format for quick lookups ---
years_needed = [BASELINE_YEAR] + CRISIS_YEARS + RECOVERY_YEARS + [2005, 2006, 2010, 2011, 2012, 2013, 2014, 2015]
df_filtered = df[df["Year"].isin(years_needed)].copy()

# Keep metadata columns
meta_cols = ["Country", "Year", "Region", "Economic_Tier"]
value_cols = FOCUS_METRICS + ["GDP_Per_Capita_Rank"]  # ensure GDP is included

df_wide = df_filtered[meta_cols + FOCUS_METRICS].copy()

# Pivot: one row per country, multi-index column (metric, year)
pivot = df_wide.pivot_table(index=["Country", "Region", "Economic_Tier"], columns="Year", values=FOCUS_METRICS)
# pivot.columns = (metric, year)

# --- Step 2: Compute crisis_impact per metric ---
# crisis_impact = max(rank in 2008, rank in 2009) - rank in 2007
impact_rows = []
for country, grp in pivot.groupby(level=0):
    row = {"Country": country}
    row["Region"] = grp.index.get_level_values("Region")[0]
    row["Economic_Tier"] = grp.index.get_level_values("Economic_Tier")[0]
    
    for metric in FOCUS_METRICS:
        try:
            baseline = grp[(metric, BASELINE_YEAR)].values[0]
            crisis_max = max(
                grp[(metric, 2008)].values[0] if (metric, 2008) in grp.columns else np.nan,
                grp[(metric, 2009)].values[0] if (metric, 2009) in grp.columns else np.nan,
            )
            impact = crisis_max - baseline
            row[f"{metric}_impact"] = impact
        except Exception:
            row[f"{metric}_impact"] = np.nan
    
    impact_rows.append(row)

impact_df = pd.DataFrame(impact_rows)

# Composite impact = mean across all 5 metrics (NaN-aware)
impact_cols = [f"{m}_impact" for m in FOCUS_METRICS]
impact_df["crisis_impact_score"] = impact_df[impact_cols].mean(axis=1)

# Sort by composite score (highest = most impacted)
impact_df = impact_df.sort_values("crisis_impact_score", ascending=False).reset_index(drop=True)

print("Top 30 most impacted countries (by composite crisis_impact_score):")
print(impact_df.head(30)[["Country", "Region", "Economic_Tier", "crisis_impact_score"] + impact_cols].to_string())

top30 = impact_df.head(TOP_N).copy()
top20 = impact_df.head(20).copy()
