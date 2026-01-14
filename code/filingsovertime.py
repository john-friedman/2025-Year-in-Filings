from datamule import Book
import polars as pl
import matplotlib.pyplot as plt

book = Book()
# download data
#book.download_dataset('sec_submission_details_table')

# Read the parquet file
df = pl.read_parquet("complete_sec_submission_details_table.parquet")

# Extract year from filingDate and count filings per year
filings_per_year = (
    df
    .with_columns(pl.col("filingDate").dt.year().alias("year"))
    .filter(pl.col("year").is_between(1993, 2025))
    .group_by("year")
    .agg(pl.count().alias("total_filings"))
    .sort("year")
)

# Convert to pandas for easier plotting
filings_pd = filings_per_year.to_pandas()

# Create the first plot - Total Filings
plt.figure(figsize=(12, 6))
plt.bar(filings_pd["year"], filings_pd["total_filings"], color='steelblue', edgecolor='black', alpha=0.7)

plt.xlabel("Year", fontsize=12, fontweight='bold')
plt.ylabel("Total Filings", fontsize=12, fontweight='bold')
plt.title("Total SEC Filings Per Year", fontsize=14, fontweight='bold')
plt.grid(axis='y', alpha=0.3, linestyle='--')

# Format y-axis to show numbers with commas
ax = plt.gca()
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

# Rotate x-axis labels if there are many years
plt.xticks(rotation=45, ha='right')

plt.tight_layout()
plt.savefig('filings_per_year.png', dpi=300, bbox_inches='tight')
plt.show()

print(f"\nTotal filings by year:")
print(filings_pd.to_string(index=False))

# Find top 10 most common submission types overall
top_submission_types = (
    df
    .group_by("submissionType")
    .agg(pl.count().alias("total"))
    .sort("total", descending=True)
    .head(10)
    .select("submissionType")
    .to_series()
    .to_list()
)

print(f"\nTop 10 submission types: {top_submission_types}")

# Create second plot - Stacked bar graph by submission type (top 10 only)
filings_by_type = (
    df
    .with_columns(pl.col("filingDate").dt.year().alias("year"))
    .filter(pl.col("year").is_between(1993, 2025))
    .filter(pl.col("submissionType").is_in(top_submission_types))
    .group_by(["year", "submissionType"])
    .agg(pl.count().alias("count"))
    .sort("year")
)

# Pivot to get submission types as columns
filings_by_type_pivot = filings_by_type.pivot(
    values="count",
    index="year",
    columns="submissionType"
).fill_null(0)

# Convert to pandas
filings_type_pd = filings_by_type_pivot.to_pandas().set_index("year")

# Reorder columns by total count (descending)
column_order = filings_type_pd.sum().sort_values(ascending=False).index
filings_type_pd = filings_type_pd[column_order]

# Create stacked bar chart
plt.figure(figsize=(14, 7))
filings_type_pd.plot(kind='bar', stacked=True, figsize=(14, 7), width=0.8)

plt.xlabel("Year", fontsize=12, fontweight='bold')
plt.ylabel("Total Filings", fontsize=12, fontweight='bold')
plt.title("SEC Filings by Top 10 Submission Types Per Year (Stacked)", fontsize=14, fontweight='bold')
plt.grid(axis='y', alpha=0.3, linestyle='--')

# Format y-axis to show numbers with commas
ax = plt.gca()
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x):,}'))

plt.xticks(rotation=45, ha='right')
plt.legend(title='Submission Type', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=9)

plt.tight_layout()
plt.savefig('filings_by_type_stacked_top10.png', dpi=300, bbox_inches='tight')
plt.show()

print(f"\nFilings by top 10 submission types:")
print(filings_by_type_pivot)