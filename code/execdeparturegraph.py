import polars as pl
import matplotlib.pyplot as plt
import csv
from datamule import format_accession

departure_accessions = set()
with open('8k_2025_departures.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        text = row['item502']
        departure_appears_twice = text.lower().count("departure") >= 2
        if departure_appears_twice:
            standardized = format_accession(row['accession'], 'dash')
            departure_accessions.add(standardized)

print(f"Found {len(departure_accessions)} departure filings in CSV")

df = pl.read_parquet("sec_master_submissions.parquet")

departure_filings = (
    df
    .filter(pl.col("submissionType").is_in(["8-K", "8-K/A"]))
    .filter(pl.col("accessionNumber").is_in(list(departure_accessions)))
    .with_columns([
        pl.col("acceptanceDateTime").dt.weekday().alias("weekday"),
        pl.col("acceptanceDateTime").dt.hour().alias("hour"),
        pl.col("acceptanceDateTime").dt.strftime("%A").alias("day_name")
    ])
    .filter(pl.col("weekday") < 6)
    .with_columns(
        pl.when((pl.col("hour") >= 9) & (pl.col("hour") < 16))
        .then(pl.lit("during_market"))
        .otherwise(pl.lit("after_market"))
        .alias("timing")
    )
)

print(f"\nMatched {len(departure_filings)} departure filings with timing data")

daily_stats = (
    departure_filings
    .group_by(["weekday", "day_name", "timing"])
    .agg(pl.count().alias("count"))
    .sort("weekday")
)

pivoted = daily_stats.pivot(
    index=["weekday", "day_name"],
    columns="timing",
    values="count"
).fill_null(0).sort("weekday")

pivoted_with_pct = pivoted.with_columns([
    (pl.col("during_market") + pl.col("after_market")).alias("total"),
]).with_columns([
    ((pl.col("during_market") / pl.col("total")) * 100).alias("pct_during_market"),
    ((pl.col("after_market") / pl.col("total")) * 100).alias("pct_after_market")
])

total_during = pivoted["during_market"].sum()
total_after = pivoted["after_market"].sum()
total_all = total_during + total_after

print(f"\nOVERALL STATS:")
print(f"Total departure filings (Mon-Fri): {total_all}")
print(f"During market hours (9:30 AM - 4:00 PM ET): {total_during} ({(total_during/total_all)*100:.1f}%)")
print(f"After market hours: {total_after} ({(total_after/total_all)*100:.1f}%)")

days = pivoted_with_pct["day_name"].to_list()
during_market = pivoted_with_pct["during_market"].to_list()
after_market = pivoted_with_pct["after_market"].to_list()

fig, ax = plt.subplots(figsize=(12, 6))

ax.bar(days, during_market, label='During Market (9:30 AM - 4 PM ET)', color='#2ecc71', alpha=0.8)
ax.bar(days, after_market, bottom=during_market, label='After Market', color='#e74c3c', alpha=0.8)

ax.set_xlabel('Day of Week', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Departure Filings', fontsize=12, fontweight='bold')
ax.set_title('2025 8-K Departure Filings by Day and Market Timing', fontsize=14, fontweight='bold')
ax.legend(loc='upper left', bbox_to_anchor=(.25, 1), fontsize=10)
ax.grid(axis='y', alpha=0.3, linestyle='--')

for i, (during, after) in enumerate(zip(during_market, after_market)):
    if during > 0:
        ax.text(i, during/2, f'{during}', ha='center', va='center', fontsize=10, fontweight='bold')
    if after > 0:
        ax.text(i, during + after/2, f'{after}', ha='center', va='center', fontsize=10, fontweight='bold')

plt.savefig('departure_filings_timing_analysis.png', dpi=300, bbox_inches='tight')
print("\nGraph saved as 'departure_filings_timing_analysis.png'")
plt.show()