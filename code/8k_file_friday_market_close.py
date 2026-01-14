from datamule import Book
import polars as pl
import matplotlib.pyplot as plt

book = Book()
# download data
# book.download_dataset('sec_master_submissions')

# Read the parquet file
df = pl.read_parquet("sec_master_submissions.parquet")

# Filter for 8-K filings on Fridays and categorize by market timing
friday_8k_filings = (
    df
    .filter(pl.col("submissionType").is_in(["8-K", "8-K/A"]))
    .with_columns([
        pl.col("acceptanceDateTime").dt.year().alias("year"),
        pl.col("acceptanceDateTime").dt.weekday().alias("weekday"),
        pl.col("acceptanceDateTime").dt.hour().alias("hour"),
        pl.col("acceptanceDateTime").dt.strftime("%A").alias("day_name")
    ])
    # Filter for Fridays only (weekday 5, where Monday=0)
    .filter(pl.col("weekday") == 5)
    .filter(pl.col("year").is_between(1993, 2025))
    # Categorize by market close (4 PM = 16:00)
    .with_columns(
        pl.when(pl.col("hour") < 16)
        .then(pl.lit("before_close"))
        .otherwise(pl.lit("after_close"))
        .alias("timing")
    )
)

# Print sample of the actual Friday filings to verify
print("SAMPLE OF FRIDAY 8-K FILINGS:")
print(friday_8k_filings.select(["accessionNumber", "filingDate", "acceptanceDateTime", "submissionType", "day_name", "weekday", "hour", "timing"]).head(20))

# Calculate 2025 stats
all_8k_2025 = df.filter(
    pl.col("submissionType").is_in(["8-K", "8-K/A"])
).filter(
    pl.col("acceptanceDateTime").dt.year() == 2025
)
total_8k_2025 = len(all_8k_2025)

friday_2025 = friday_8k_filings.filter(pl.col("year") == 2025)
after_close_friday_2025 = len(friday_2025.filter(pl.col("timing") == "after_close"))

if total_8k_2025 > 0:
    pct_after_close = (after_close_friday_2025 / total_8k_2025) * 100
    print(f"\n2025 8-K STATS:")
    print(f"Total 8-Ks filed in 2025: {total_8k_2025}")
    print(f"Friday after market close 8-Ks: {after_close_friday_2025}")
    print(f"Percent of total 8-Ks filed after market close on Friday: {pct_after_close:.2f}%")
else:
    print("\nNo 8-K filings found for 2025")

# Group for the chart
filings_data = (
    friday_8k_filings
    .group_by(["year", "timing"])
    .agg(pl.count().alias("count"))
    .sort("year")
)

# Pivot to get before_close and after_close as separate columns
pivoted = filings_data.pivot(
    index="year",
    columns="timing",
    values="count"
).fill_null(0)

# Convert to pandas for easier plotting (or use polars directly)
plot_df = pivoted.sort("year")

# Extract data for plotting
years = plot_df["year"].to_list()
before_close = plot_df["before_close"].to_list() if "before_close" in plot_df.columns else [0] * len(years)
after_close = plot_df["after_close"].to_list() if "after_close" in plot_df.columns else [0] * len(years)

# Create stacked bar chart
fig, ax = plt.subplots(figsize=(14, 7))

ax.bar(years, before_close, label='Before Market Close (< 4 PM ET)', color='steelblue', alpha=0.8)
ax.bar(years, after_close, bottom=before_close, label='After Market Close (≥ 4 PM ET)', color='coral', alpha=0.8)

ax.set_xlabel('Year', fontsize=12)
ax.set_ylabel('Number of 8-K Filings', fontsize=12)
ax.set_title('Friday 8-K Filings: Before vs After Market Close by Year', fontsize=14, fontweight='bold')
ax.legend(loc='upper left')
ax.grid(axis='y', alpha=0.3, linestyle='--')

plt.tight_layout()

# Save the figure
plt.savefig('friday_8k_filings_by_market_timing.png', dpi=300, bbox_inches='tight')
print("\nGraph saved as 'friday_8k_filings_by_market_timing.png'")

plt.show()