from datamule import Submission

citi = Submission(url='https://www.sec.gov/Archives/edgar/data/831001/000083100125000067/0000831001-25-000067.txt')
blkstone = Submission(url='https://www.sec.gov/Archives/edgar/data/1803498/000180349825000021/0001803498-25-000021.txt')

for doc in citi:
    if doc.type == '10-K' and doc.extension in ['.htm','.html']:
        print(len(doc.text))

for doc in blkstone:
    if doc.type == '10-K' and doc.extension in ['.htm','.html']:
        print(len(doc.text))