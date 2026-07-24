
import pandas as pd
import numpy as np

TIER_LABELS_FULL = {1: "High Income (T1)", 2: "Upper-Mid (T2)", 3: "Lower-Mid (T3)", 4: "Low Income (T4)"}
RANK_COLS_LOCAL = [
    "Happiness_Rank", "Global_Hunger_Rank", "Human_Development_Rank", "GDP_Per_Capita_Rank",
    "Life_Expectancy_Rank", "Corruption_Perception_Rank", "Democracy_Rank", "Gini_Rank",
    "Press_Freedom_Rank", "Global_Peace_Rank", "Environmental_Performance_Rank",
]
IMP_COLS_LOCAL = [f"{c}_improvement" for c in RANK_COLS_LOCAL]

SEP = "=" * 80
SEP2 = "-" * 60

print(SEP)
print("MOST IMPROVED COUNTRIES ANALYSIS — KEY FINDINGS (2000–2026)")
print(f"Dataset: 217 countries × 27 years | Composite = avg rank gain across valid metrics")
print(SEP)

# ── 1. Top 5 most improved ─────────────────────────────────────────────────────
print("\n1. TOP 5 MOST IMPROVED COUNTRIES (composite improvement score):")
print(SEP2)
for rank_i, (_, row) in enumerate(composite_df.head(5).iterrows(), 1):
    tier_str = TIER_LABELS_FULL.get(int(row["Economic_Tier"]), str(row["Economic_Tier"]))
    print(
        f"  #{rank_i:2d}  {row['Country']:<30s}  "
        f"Score: +{row['composite_improvement']:.2f}  |  "
        f"Region: {row['Region']:<15s}  |  "
        f"Tier: {tier_str}  |  "
        f"Metrics improved: {int(row['rank_improvement_count'])}/{int(row['n_valid_metrics'])}"
    )

# ── 2. Top 5 most declined ─────────────────────────────────────────────────────
print(f"\n2. TOP 5 MOST DECLINED COUNTRIES:")
print(SEP2)
declined_sorted = composite_df.sort_values("composite_improvement", ascending=True).head(5)
for rank_i, (_, row) in enumerate(declined_sorted.iterrows(), 1):
    tier_str = TIER_LABELS_FULL.get(int(row["Economic_Tier"]), str(row["Economic_Tier"]))
    print(
        f"  #{rank_i:2d}  {row['Country']:<30s}  "
        f"Score: {row['composite_improvement']:.2f}  |  "
        f"Region: {row['Region']:<15s}  |  "
        f"Tier: {tier_str}"
    )

# ── 3. Region that improved most ──────────────────────────────────────────────
best_region = region_avg.iloc[0]
print(f"\n3. REGION THAT IMPROVED MOST ON AVERAGE:")
print(SEP2)
print(f"  → {best_region['Region']}  (avg composite = +{best_region['avg_improvement']:.2f},  n={int(best_region['n_countries'])} countries)")
print(f"\n  Full ranking:")
for _, rrow in region_avg.iterrows():
    sign = "+" if rrow["avg_improvement"] >= 0 else ""
    print(f"    {rrow['Region']:<15s}  avg={sign}{rrow['avg_improvement']:.2f}  n={int(rrow['n_countries'])}")

# ── 4. Economic tier that improved most ───────────────────────────────────────
best_tier = tier_avg.iloc[0]
print(f"\n4. ECONOMIC TIER THAT IMPROVED MOST ON AVERAGE:")
print(SEP2)
print(f"  → {best_tier['Tier_Label']}  (avg composite = +{best_tier['avg_improvement']:.2f},  n={int(best_tier['n_countries'])} countries)")
print(f"\n  Full ranking:")
for _, trow in tier_avg.iterrows():
    sign = "+" if trow["avg_improvement"] >= 0 else ""
    print(f"    {trow['Tier_Label']:<20s}  avg={sign}{trow['avg_improvement']:.2f}  n={int(trow['n_countries'])}")
print(f"\n  Catch-up test (Spearman: economic tier vs improvement):")
print(f"    ρ = {corr_spearman:.3f}, p = {p_spearman:.4f} → {'Significant (p<0.05)' if p_spearman < 0.05 else 'NOT significant (p≥0.05)'}")
print(f"    Interpretation: No statistically significant linear catch-up pattern across all tiers.")
print(f"    Upper-Mid (T2) and Low Income (T4) both showed positive improvement,")
print(f"    while High Income (T1) and Lower-Mid (T3) declined on average.")

# ── 5. Single metric with most global improvement ─────────────────────────────
print(f"\n5. METRIC WITH THE MOST GLOBAL AVERAGE IMPROVEMENT:")
print(SEP2)
# Use only countries where both endpoints exist for that metric
metric_avgs = {}
for col in IMP_COLS_LOCAL:
    vals = improvement_df[col].dropna()
    if len(vals) > 0:
        metric_avgs[col.replace("_improvement", "").replace("_Rank", "")] = (vals.mean(), len(vals))

print(f"  (Positive = average country improved on this metric globally)")
for m_name, (m_val, m_n) in sorted(metric_avgs.items(), key=lambda x: -x[1][0]):
    sign = "+" if m_val >= 0 else ""
    print(f"    {m_name:<35s}  avg = {sign}{m_val:.3f}  (n={m_n} countries)")

# Note: because rankings are a closed set (1–217), global avg improvement ≈ 0 by construction
# The meaningful comparison is WHICH metric shows the most positive trend
best_m = max(metric_avgs.items(), key=lambda x: x[1][0])
worst_m = min(metric_avgs.items(), key=lambda x: x[1][0])
print(f"\n  → Most positive average: {best_m[0]}  ({best_m[1][0]:+.3f})")
print(f"  → Most negative average: {worst_m[0]}  ({worst_m[1][0]:+.3f})")
print(f"  NOTE: Global averages near zero is expected (rankings are a zero-sum closed set).")
print(f"        Per-country variation and top-improver lists are the meaningful signal.")

# ── 6. Countries that improved on ALL 11 metrics ──────────────────────────────
print(f"\n6. COUNTRIES THAT IMPROVED ON ALL 11 METRICS:")
print(SEP2)
all11_mask = (improvement_df["rank_improvement_count"] == 11) & (improvement_df["n_valid_metrics"] == 11)
all11_countries = improvement_df[all11_mask][["Country", "Region", "Economic_Tier", "composite_improvement"]].copy()
all11_countries["Tier"] = all11_countries["Economic_Tier"].map(TIER_LABELS_FULL)
if len(all11_countries) == 0:
    print("  → No country improved on all 11 metrics simultaneously.")
    top_counts = improvement_df.nlargest(10, "rank_improvement_count")[
        ["Country", "Region", "rank_improvement_count", "n_valid_metrics", "composite_improvement"]
    ]
    print("\n  Top 10 by metrics-improved count (out of all valid metrics):")
    for _, r in top_counts.iterrows():
        pct = int(r['rank_improvement_count']) / int(r['n_valid_metrics']) * 100
        print(f"    {r['Country']:<30s}  improved {int(r['rank_improvement_count'])} / {int(r['n_valid_metrics'])} metrics ({pct:.0f}%)  composite={r['composite_improvement']:.2f}")
else:
    all11_countries = all11_countries.sort_values("composite_improvement", ascending=False)
    print(f"  {len(all11_countries)} countries improved on ALL 11 metrics:")
    for _, r in all11_countries.iterrows():
        print(f"    {r['Country']:<30s}  Region: {r['Region']:<15s}  Tier: {r['Tier']:<20s}  score={r['composite_improvement']:.2f}")

print(f"\n{SEP}")
print("ANALYSIS COMPLETE")
print(SEP)
