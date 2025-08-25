import re
import pandas as pd

# Read the file
with open('./data/external/espn/NFL25_CS_PPR300.txt') as f:
    text = f.read()

# Regex pattern for each player entry
pattern = r'(\d+)\.\s+\((\w+\d+)\)\s+([^,]+),\s+(\w+)\s+\$(\d+)\s+(\d+)'

# Find all matches
matches = re.findall(pattern, text)

# Convert to DataFrame
df = pd.DataFrame(matches, columns=['Rank', 'Position', 'Name', 'Team', 'Price', 'Bye'])

# Sort players by Rank (as integer)
df['Rank'] = df['Rank'].astype(int)
df_sorted = df.sort_values('Rank')
df_sorted.to_csv('data/external/espn/espn_top_300.csv', index=False)