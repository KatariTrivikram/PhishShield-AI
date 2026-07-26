import urllib.request
import os

os.makedirs("data/raw", exist_ok=True)
url = "https://raw.githubusercontent.com/jishnukoliyadan/Phishing-Website-Detection/master/Data/phishing_site_urls.csv"
try:
    print(f"Downloading dataset from {url}...")
    urllib.request.urlretrieve(url, "data/raw/urldata.csv")
    print("Download complete.")
except Exception as e:
    print(f"Failed to download: {e}")
