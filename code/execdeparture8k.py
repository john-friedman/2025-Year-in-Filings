import csv
from datamule import Portfolio
from time import time

portfolio = Portfolio('2025_8k')
portfolio.download_submissions(submission_type=['8-K','8-K/A'],document_type=['8-K','8-K/A'],filing_date=('2025-01-01','2025-12-31'))

departures = []
count = 0
s= time()
for sub in portfolio:
    if count % 100 == 0:
        print(f"count: {count}, {time()-s}")
        s = time()
    count+=1

    try:
        for doc in sub:
            if doc.type in ['8-K','8-K/A']:
                if doc.extension in ['.htm','.html']:
                    item502 = doc.get_section(title='item5.02', format='text')
                    if len(item502) == 1:
                        departures.append({'accession':sub.accession,'item502':item502[0]})
    except:
        pass

# Write to CSV using csv module
with open('8k_2025_departures.csv', 'w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ['accession', 'item502']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()
    writer.writerows(departures)

print(f"Written {len(departures)} departures to 8k_2025_departures.csv")