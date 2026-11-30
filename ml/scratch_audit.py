import pandas as pd
import numpy as np

# Load dataset
df = pd.read_csv('data/raw/urldata.csv')
if 'url' in df.columns:
    df.rename(columns={'url': 'URL'}, inplace=True)
if 'label' in df.columns:
    df.rename(columns={'label': 'Label'}, inplace=True)

df['Label'] = df['Label'].astype(str).str.strip().str.lower()
df['Label'] = df['Label'].map({'bad': 1, 'good': 0, 'phishing': 1, 'legitimate': 0, '1': 1, '0': 0})
df = df.dropna(subset=['Label'])
df['Label'] = df['Label'].astype(int)

# Calculate url_length and equals_count
df['url_length'] = df['URL'].apply(len)
df['equals_count'] = df['URL'].apply(lambda x: x.count('='))

print("=== Legitimate URLs (Label=0) ===")
legit = df[df['Label'] == 0]
print(f"Count: {len(legit)}")
print(f"URL Length -> Min: {legit['url_length'].min()}, Max: {legit['url_length'].max()}, Mean: {legit['url_length'].mean():.2f}")
print(f"Equals Count -> Min: {legit['equals_count'].min()}, Max: {legit['equals_count'].max()}, Mean: {legit['equals_count'].mean():.2f}")

print("\n=== Phishing URLs (Label=1) ===")
phish = df[df['Label'] == 1]
print(f"Count: {len(phish)}")
print(f"URL Length -> Min: {phish['url_length'].min()}, Max: {phish['url_length'].max()}, Mean: {phish['url_length'].mean():.2f}")
print(f"Equals Count -> Min: {phish['equals_count'].min()}, Max: {phish['equals_count'].max()}, Mean: {phish['equals_count'].mean():.2f}")
