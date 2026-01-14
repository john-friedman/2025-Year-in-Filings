from datamule import Book, Portfolio, format_accession
import polars as pl

book = Book()

# uncomment to download
#book.download_dataset("sec_master_submissions")

# Read the parquet file
df = pl.read_parquet("sec_master_submissions.parquet")

# Process the data
result = (
    df
    .unique(subset=["accessionNumber"]) 
    .drop("cik")
    .filter(pl.col("filingDate").dt.year() == 2025)
    .select(["accessionNumber", "submissionType", "filingDate", "size"])
    .with_columns(
        pl.col('accessionNumber').map_elements(
            lambda x: format_accession(x, 'int'),
            return_dtype=pl.Int64
        )
    )
    .sort("size", descending=True)
    .head(10)
)

portfolio = Portfolio('sizecomparison')
# uncomment to download
#portfolio.download_submissions(accession_numbers=result['accessionNumber'].to_list())

# Calculate actual submission sizes from batch tar
parsed_sizes = []
for sub in portfolio:
    # Get size from batch tar
    total_size = 0
    
    if sub.batch_tar_path is not None:
        # Access the tar handle with proper locking
        with sub.portfolio_ref.batch_tar_locks[sub.batch_tar_path]:
            tar_handle = sub.portfolio_ref.batch_tar_handles[sub.batch_tar_path]
            
            # Sum sizes of all files in this submission's folder
            for member in tar_handle.getmembers():
                if member.name.startswith(f"{sub.accession}/"):
                    total_size += member.size
    
    parsed_sizes.append({
        'accessionNumber': format_accession(sub.accession, 'int'),
        'parsed_size_bytes': total_size
    })

# Create dataframe with parsed sizes
parsed_df = pl.DataFrame(parsed_sizes)

# Join with original result
final_result = result.join(parsed_df, on='accessionNumber', how='left')

# Write to CSV
final_result.write_csv("sec_submissions_2025_top10.csv")

print(f"\nFinal data with parsed sizes:")
print(final_result)
print(f"\nData written to sec_submissions_2025_top10.csv")