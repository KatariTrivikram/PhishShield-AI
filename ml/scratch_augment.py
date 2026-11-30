import pandas as pd
import random

# Generate long legitimate URLs
base_urls = [
    'https://www.google.com/search?q=whatsapp+web',
    'https://www.google.com/search?q=phishing+detection',
    'https://www.google.com/search?q=machine+learning+tutorial',
    'https://web.whatsapp.com/',
    'https://accounts.google.com/o/oauth2/auth/oauthchooseaccount?client_id=1046123&redirect_uri=https%3A%2F%2Fapp.example.com%2Fauth&response_type=code',
    'https://login.microsoftonline.com/common/oauth2/v2.0/authorize?client_id=...&response_type=code',
    'https://www.amazon.com/s?k=laptop&crid=2U9X&sprefix=laptop%2Caps%2C200&ref=nb_sb_noss_1',
    'https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL...&index=1',
    'https://github.com/pulls?q=is%3Aopen+is%3Apr+author%3Ausername',
    'https://app.slack.com/client/T00000000/C00000000/thread/C00000000-1234567890.123456',
    'https://jira.atlassian.net/issues/?jql=project%20%3D%20TEST%20AND%20status%20%3D%20Open'
]

# Generate more by adding random query parameters
augmented_urls = []
for _ in range(500):
    base = random.choice(base_urls)
    num_params = random.randint(3, 10)
    params = []
    for i in range(num_params):
        k = f"param_{i}_{random.randint(100,999)}"
        v = ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_', k=random.randint(10, 50)))
        params.append(f"{k}={v}")
    
    sep = '&' if '?' in base else '?'
    long_url = base + sep + '&'.join(params)
    augmented_urls.append(long_url)

# Read original
df_orig = pd.read_csv('data/raw/urldata.csv')
# Find actual column names
url_col = 'url' if 'url' in df_orig.columns else 'URL'
label_col = 'label' if 'label' in df_orig.columns else 'Label'

df_aug = pd.DataFrame({url_col: augmented_urls, label_col: ['good'] * len(augmented_urls)})

df_combined = pd.concat([df_orig.dropna(subset=[url_col, label_col]), df_aug], ignore_index=True)
# Keep only the two valid columns to be absolutely sure
df_combined = df_combined[[url_col, label_col]]
df_combined.to_csv('data/raw/urldata.csv', index=False)
print("Dataset recreated and cleaned.")
