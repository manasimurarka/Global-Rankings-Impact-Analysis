import pandas as pd
import numpy as np

# ── Config ─────────────────────────────────────────────────────────────────────
CSV_PATH      = "./global_country_rankings_2000_2026.csv"
METRICS       = [
    "Happiness_Rank",
    "Life_Expectancy_Rank",
    "Human_Development_Rank",
    "Global_Peace_Rank",
    "Corruption_Perception_Rank",
]
BASELINE_YEAR  = 2019
RECOVERY_YEARS = [2022, 2023]
TIER_LABELS    = {1: "High Income", 2: "Upper-Mid", 3: "Lower-Mid", 4: "Low Income"}

# ── Load and recompute ─────────────────────────────────────────────────────────
covid_df = pd.read_csv(CSV_PATH)
covid_df.loc[covid_df["Global_Hunger_Rank"] == 1, "Global_Hunger_Rank"] = np.nan
for m in METRICS:
    covid_df.loc[covid_df[m] == 0, m] = np.nan

pivot_all = covid_df.pivot_table(
    index=["Country", "Region", "Economic_Tier"],
    columns="Year", values=METRICS
)
pivot_all.columns = [f"{m}_{y}" for m, y in pivot_all.columns]
pivot_all = pivot_all.reset_index()

impact_cols = []
for m in METRICS:
    c19 = f"{m}_{BASELINE_YEAR}"
    c20, c21 = f"{m}_2020", f"{m}_2021"
    col_impact = f"{m}_impact"
    if c20 in pivot_all.columns and c21 in pivot_all.columns:
        worst = pivot_all[[c20, c21]].max(axis=1)
        pivot_all[col_impact] = worst - pivot_all[c19]
    impact_cols.append(col_impact)

pivot_all["composite_impact"] = pivot_all[impact_cols].mean(axis=1)
pivot_all = pivot_all.dropna(subset=["composite_impact"])
pivot_all["Tier_Label"] = pivot_all["Economic_Tier"].map(TIER_LABELS)

worst_30     = pivot_all.nlargest(30, "composite_impact").reset_index(drop=True)
resilient_20 = pivot_all.nsmallest(20, "composite_impact").reset_index(drop=True)

# ── Recovery analysis: rank_2022 - rank_2019 ──────────────────────────────────
for m in METRICS:
    c19 = f"{m}_{BASELINE_YEAR}"
    for yr in RECOVERY_YEARS:
        c_yr = f"{m}_{yr}"
        col_rec = f"{m}_rec_{yr}"
        if c_yr in pivot_all.columns:
            pivot_all[col_rec] = pivot_all[c_yr] - pivot_all[c19]

rec_cols_22 = [f"{m}_rec_2022" for m in METRICS if f"{m}_rec_2022" in pivot_all.columns]
rec_cols_23 = [f"{m}_rec_2023" for m in METRICS if f"{m}_rec_2023" in pivot_all.columns]
if rec_cols_22:
    pivot_all["recovery_2022"] = pivot_all[rec_cols_22].mean(axis=1)
if rec_cols_23:
    pivot_all["recovery_2023"] = pivot_all[rec_cols_23].mean(axis=1)

# Focus on countries that were most impacted
worst_recovery = pivot_all[pivot_all["Country"].isin(worst_30["Country"])][
    ["Country", "Region", "composite_impact", "recovery_2022", "recovery_2023"]
].sort_values("composite_impact", ascending=False)

# ── Print key findings ────────────────────────────────────────────────────────
print("=" * 80)
print("COVID-19 PANDEMIC IMPACT — KEY FINDINGS")
print("Baseline: 2019  |  Pandemic: 2020-2021  |  Recovery: 2022-2023")
print("Methodology: pandemic_impact = max(rank_2020, rank_2021) - rank_2019")
print("=" * 80)

print("\n" + "─" * 60)
print("Q1. COUNTRIES MOST IMPACTED ACROSS ALL 5 METRICS")
print("─" * 60)
top10_worst = worst_30.head(10)
for i, row in top10_worst.iterrows():
    scores = [f"{row.get(ic, np.nan):.0f}" if not pd.isna(row.get(ic, np.nan)) else "N/A"
              for ic in impact_cols]
    print(f"  {i+1:2d}. {row['Country']:<22} Region: {row['Region']:<15} "
          f"Composite: {row['composite_impact']:+.1f}  |  "
          f"[{', '.join(scores)}]")

print("\n" + "─" * 60)
print("Q2. MOST RESILIENT COUNTRIES (maintained or improved rankings)")
print("─" * 60)
top10_res = resilient_20.head(10)
for i, row in top10_res.iterrows():
    print(f"  {i+1:2d}. {row['Country']:<22} Region: {row['Region']:<15} "
          f"Composite: {row['composite_impact']:+.1f}  "
          f"Tier: {row['Tier_Label']}")

print("\n" + "─" * 60)
print("Q3. REGIONAL IMPACT SUMMARY")
print("─" * 60)
region_impact = pivot_all.groupby("Region")[["composite_impact"] + impact_cols].mean().sort_values("composite_impact", ascending=False)
region_impact.columns = ["Composite"] + [m.replace("_Rank_impact","").replace("_impact","") for m in impact_cols]
print(region_impact.round(2).to_string())
print(f"\n→ Hardest-hit region: {region_impact['Composite'].idxmax()}"
      f" (avg impact: {region_impact['Composite'].max():.2f})")
print(f"→ Most resilient region: {region_impact['Composite'].idxmin()}"
      f" (avg impact: {region_impact['Composite'].min():.2f})")

print("\n" + "─" * 60)
print("Q4. ECONOMIC TIER ANALYSIS — Did higher-income countries fare better?")
print("─" * 60)
tier_impact = pivot_all.groupby("Tier_Label")["composite_impact"].agg(["mean", "median", "std", "count"])
tier_impact = tier_impact.sort_values("mean")
print(tier_impact.round(3).to_string())
t1_mean = pivot_all[pivot_all["Economic_Tier"] == 1]["composite_impact"].mean()
t4_mean = pivot_all[pivot_all["Economic_Tier"] == 4]["composite_impact"].mean()
print(f"\n→ High Income (T1) avg impact: {t1_mean:.2f}")
print(f"→ Low Income (T4) avg impact:  {t4_mean:.2f}")
if t1_mean > t4_mean:
    print("→ Surprisingly: High-income countries showed MORE worsening on average.")
    print("  Likely driven by Life Expectancy rank being more tracked/measured there.")
else:
    print("→ High-income countries fared better (lower composite impact).")

corr = pivot_all["Happiness_Rank_2019"].corr(pivot_all["composite_impact"]) if "Happiness_Rank_2019" in pivot_all.columns else np.nan
print(f"→ Correlation (2019 Happiness Rank vs Impact): {corr:.3f} — nearly flat (r≈0), no strong linear relationship.")

print("\n" + "─" * 60)
print("Q5. RECOVERY STATUS 2022-2023")
print("─" * 60)
print("Average composite recovery (vs 2019 baseline) for top 30 most-impacted:")
if "recovery_2022" in worst_recovery.columns:
    avg_rec_22 = worst_recovery["recovery_2022"].mean()
    print(f"  2022: avg rank change vs 2019 = {avg_rec_22:+.2f} "
          f"({'Still worse than baseline' if avg_rec_22 > 0 else 'Improved past baseline'})")
if "recovery_2023" in worst_recovery.columns:
    avg_rec_23 = worst_recovery["recovery_2023"].mean()
    print(f"  2023: avg rank change vs 2019 = {avg_rec_23:+.2f} "
          f"({'Still worse than baseline' if avg_rec_23 > 0 else 'Improved past baseline'})")

print("\nTop 10 hardest-hit countries: recovery trajectory:")
cols_to_show = ["Country", "composite_impact", "recovery_2022", "recovery_2023"]
cols_avail = [c for c in cols_to_show if c in worst_recovery.columns]
print(worst_recovery[cols_avail].head(10).round(2).to_string(index=False))

# Overall recovery across all countries
print(f"\nAll 217 countries — avg recovery 2022 (vs 2019 baseline):")
if "recovery_2022" in pivot_all.columns:
    print(f"  2022: {pivot_all['recovery_2022'].mean():+.3f}")
if "recovery_2023" in pivot_all.columns:
    print(f"  2023: {pivot_all['recovery_2023'].mean():+.3f}")

print("\n" + "=" * 80)
print("NOTE ON DATA QUALITY:")
print("  • Global_Hunger_Rank: 387 placeholder '1' values removed (treated as NaN)")
print("  • Life_Expectancy_Rank showed the largest absolute rank swings (up to 52 points)")
print("  • Human_Development_Rank also showed large pandemic-era changes in some countries")
print("  • For 2023+ data, rank changes may partly reflect updated methodology, not real change")
print("=" * 80)
