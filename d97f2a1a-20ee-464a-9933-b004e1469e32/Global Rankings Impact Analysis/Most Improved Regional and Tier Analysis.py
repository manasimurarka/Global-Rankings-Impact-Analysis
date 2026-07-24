
import pandas as pd
import numpy as np
from scipy import stats

# ── Step 4 — Regional & tier analysis ─────────────────────────────────────────
TIER_LABELS = {1: "High Income (T1)", 2: "Upper-Mid (T2)", 3: "Lower-Mid (T3)", 4: "Low Income (T4)"}

IMP_COLS = [f"{c}_improvement" for c in RANK_COLS]

# Average composite improvement by Region
region_avg = (
    composite_df.groupby("Region")["composite_improvement"]
    .agg(["mean", "median", "count"])
    .sort_values("mean", ascending=False)
    .rename(columns={"mean": "avg_improvement", "median": "median_improvement", "count": "n_countries"})
    .reset_index()
)
print("=== Average Composite Improvement by Region ===")
print(region_avg.to_string(index=False))

# Average composite improvement by Economic Tier
tier_avg = (
    composite_df.groupby("Economic_Tier")["composite_improvement"]
    .agg(["mean", "median", "count"])
    .sort_values("mean", ascending=False)
    .rename(columns={"mean": "avg_improvement", "median": "median_improvement", "count": "n_countries"})
    .reset_index()
)
tier_avg["Tier_Label"] = tier_avg["Economic_Tier"].map(TIER_LABELS)
print("\n=== Average Composite Improvement by Economic Tier ===")
print(tier_avg[["Tier_Label", "avg_improvement", "median_improvement", "n_countries"]].to_string(index=False))

# ── Do lower-income countries improve faster? ──────────────────────────────────
# Test: correlation between Economic_Tier and composite_improvement
# (Higher tier number = lower income)
tier_nums = composite_df["Economic_Tier"].values
improvements = composite_df["composite_improvement"].values
corr_spearman, p_spearman = stats.spearmanr(tier_nums, improvements)
corr_pearson, p_pearson   = stats.pearsonr(tier_nums, improvements)

print(f"\n=== Do Lower-Income Countries Improve Faster? ===")
print(f"Spearman r = {corr_spearman:.3f}  (p = {p_spearman:.4f})")
print(f"Pearson  r = {corr_pearson:.3f}  (p = {p_pearson:.4f})")
if corr_spearman < 0 and p_spearman < 0.05:
    print("→ YES: Statistically significant negative correlation → lower-income tiers improve MORE on average.")
elif corr_spearman > 0 and p_spearman < 0.05:
    print("→ OPPOSITE: Higher-income countries improve more on average.")
else:
    print("→ No statistically significant relationship (p >= 0.05).")

# Per-tier averages by each metric
print("\n=== Per-Metric Average Improvement by Tier ===")
metric_tier = composite_df.groupby("Economic_Tier")[IMP_COLS].mean()
metric_tier.index = metric_tier.index.map(TIER_LABELS)
metric_tier.columns = [c.replace("_improvement", "") for c in metric_tier.columns]
print(metric_tier.round(2).to_string())

# Per-region per-metric averages (for Chart 5)
KEY_METRICS = ["Happiness_Rank", "Human_Development_Rank", "GDP_Per_Capita_Rank",
               "Life_Expectancy_Rank", "Democracy_Rank", "Press_Freedom_Rank"]
key_imp_cols = [f"{c}_improvement" for c in KEY_METRICS]

region_metric_avg = composite_df.groupby("Region")[key_imp_cols].mean()
region_metric_avg.columns = [c.replace("_Rank_improvement", "") for c in region_metric_avg.columns]
region_composite_order = region_avg.set_index("Region")["avg_improvement"].to_dict()
region_metric_avg["_composite"] = region_metric_avg.index.map(region_composite_order)
region_metric_avg = region_metric_avg.sort_values("_composite", ascending=False).drop(columns="_composite")

print("\n=== Per-Region Per-Key-Metric Avg Improvement (for Chart 5) ===")
print(region_metric_avg.round(2).to_string())
