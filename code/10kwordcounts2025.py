import csv
from datamule import Portfolio
from time import time

portfolio = Portfolio('2025_10k')
#uncomment to download, should take about a minute.
#portfolio.download_submissions(submission_type='10-K', document_type='10-K', filing_date=('2025-01-01', '2025-12-31'))

results = []
count = 0 
s= time()
for sub in portfolio:

    count+=1
    if count % 10 == 0:
        print(f"count: {count}, {time()-s}")
        s=time()

    for doc in sub:
        try:
            if doc.extension in ['.htm', '.html']:
                text = doc.text
                wordcount = len(text.split())
                accession = sub.accession
                results.append({'accession': accession, 'words': wordcount, 'chars': len(text)})
        except:
            pass

with open('tenkwordcounts.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['accession', 'words','chars'])
    writer.writeheader()
    writer.writerows(results)