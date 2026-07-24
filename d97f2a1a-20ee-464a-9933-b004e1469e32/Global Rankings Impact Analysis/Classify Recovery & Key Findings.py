import pandas as pd
import numpy as np

# --- Config ---
FOCUS_METRICS = [
    "GDP_Per_Capita_Rank",
    "Happiness_Rank",
    "Human_Development_Rank",
    "Corruption_Perception_Rank",
    "Democracy_Rank",
]
BASELINE_YEAR = 2007
GDP_METRIC = "GDP_Per_Capita_Rank"
TOP_N = 30

# For recovery, we use GDP_Per_Capita_Rank as specified
# Recovered = rank in checkpoint_year <= rank in 2007 (lower rank number = better)

def classify_recovery(country, pivot_df):
    """Return recovery category for a given country based on GDP_Per_Capita_Rank."""
    try:
        grp = pivot_df.loc[country]
    except KeyError:
        return "No Data"
    
    def get_val(year):
        if (GDP_METRIC, year) in grp.index:
            val = grp[(GDP_METRIC, year)]
            return val if not pd.isna(val) else None
        return None
    
    baseline = get_val(BASELINE_YEAR)
    if baseline is None:
        return "No Data"
    
    # "Recovered" = rank back to 2007 level or better (rank number <= baseline)
    r2010 = get_val(2010)
    r2012 = get_val(2012)
    r2014 = get_val(2014)
    
    if r2010 is not None and r2010 <= baseline:
        return "Recovered ≤1yr"
    elif r2012 is not None and r2012 <= baseline:
        return "Recovered ≤3yr"
    elif r2014 is not None and r2014 <= baseline:
        return "Recovered ≤5yr"
    else:
        return "No recovery by 5yr"

# pivot for recovery classification (re-derive using country as index)
years_needed_rec = [BASELINE_YEAR, 2008, 2009, 2010, 2012, 2014]
df_rec = df[df["Year"].isin(years_needed_rec)].copy()
pivot_rec = df_rec.pivot_table(
    index=["Country"], columns="Year", values=FOCUS_METRICS
)

top30_countries = top30["Country"].tolist()

# Classify recovery for each top-30 country
recovery_labels = []
for country in top30_countries:
    label = classify_recovery(country, pivot_rec)
    recovery_labels.append({"Country": country, "Recovery_Category": label})

recovery_df = pd.DataFrame(recovery_labels)
top30_with_recovery = top30.merge(recovery_df, on="Country")

print("Recovery classification for Top 30 most impacted countries:")
print(top30_with_recovery[["Country", "Region", "crisis_impact_score", "Recovery_Category"]].to_string())

# --- Key Findings ---
print("\n" + "="*60)
print("KEY FINDINGS")
print("="*60)

# 1. Which region was hit hardest?
region_impact = top30.groupby("Region")["crisis_impact_score"].mean().sort_values(ascending=False)
print("\n1. Average crisis impact by region (top 30 countries):")
print(region_impact.to_string())
all_region_impact = impact_df.groupby("Region")["crisis_impact_score"].mean().sort_values(ascending=False)
print("\nAll countries - average impact by region:")
print(all_region_impact.to_string())
hardest_region = all_region_impact.index[0]
print(f"\n→ Hardest hit region: {hardest_region} (avg score: {all_region_impact.iloc[0]:.2f})")

# 2. Recovery distribution
print("\n2. Recovery timeline distribution (Top 30):")
cat_counts = top30_with_recovery["Recovery_Category"].value_counts()
print(cat_counts.to_string())

# 3. Which countries never recovered by 2014?
no_recovery = top30_with_recovery[top30_with_recovery["Recovery_Category"] == "No recovery by 5yr"]["Country"].tolist()
print(f"\n3. Countries with no GDP recovery by 2014 (from top 30):")
print(", ".join(no_recovery) if no_recovery else "None")

# 4. Which bounced back fastest?
fastest = top30_with_recovery[top30_with_recovery["Recovery_Category"] == "Recovered ≤1yr"]["Country"].tolist()
print(f"\n4. Fastest recovery (≤1yr) countries:")
print(", ".join(fastest) if fastest else "None")

# 5. Top 10 for line chart
top10_countries = top30["Country"].head(10).tolist()
print(f"\n5. Top 10 for line chart: {top10_countries}")

# Store for viz
recovery_counts = cat_counts.reset_index()
recovery_counts.columns = ["Recovery_Category", "Count"]
