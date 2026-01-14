import pandas as pd

df = pd.read_csv('tenkwordcounts.csv')
print(df.nlargest(10, 'words'))