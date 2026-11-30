import re
from urllib.parse import urlparse
import difflib

# Curated list of commonly phished brand domains
TARGET_BRANDS = [
    "paypal.com", "google.com", "apple.com", "microsoft.com",
    "amazon.com", "facebook.com", "chase.com", "wellsfargo.com",
    "bankofamerica.com", "netflix.com"
]

SUSPICIOUS_KEYWORDS = ["login", "verify", "secure", "account", "update", "confirm"]

def get_brand_impersonation_score(domain: str) -> float:
    """
    Computes the maximum similarity (0 to 1) of the given domain against target brands.
    If the domain is an EXACT match for a target brand, the score is 0 (it is the real brand).
    If it is highly similar but not exact, the score approaches 1 (impersonation).
    """
    if not domain:
        return 0.0
    
    # Strip common prefixes
    clean_domain = re.sub(r'^(www\.)', '', domain.lower())
    
    if clean_domain in TARGET_BRANDS:
        return 0.0  # Legitimate exact match
    
    max_similarity = 0.0
    for brand in TARGET_BRANDS:
        sim = difflib.SequenceMatcher(None, clean_domain, brand).ratio()
        if sim > max_similarity:
            max_similarity = sim
            
    return max_similarity

def extract_features(url: str) -> dict:
    """
    Extracts lexical, structural, keyword, and impersonation features from a raw URL.
    Returns a dictionary of features suitable for the ML model.
    """
    if not isinstance(url, str):
        url = str(url)

    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url

    try:
        parsed = urlparse(url)
        domain = parsed.netloc
        path = parsed.path
    except Exception:
        parsed = None
        domain = ""
        path = ""
        
    features = {}
    
    # Advanced Lexical Features (Capped to prevent spurious correlations with long legitimate URLs)
    features['url_length'] = min(len(url), 100)
    features['domain_length'] = min(len(domain), 50)
    features['path_length'] = min(len(path), 50)
    
    # Character frequencies
    features['dot_count'] = url.count('.')
    features['hyphen_count'] = url.count('-')
    features['slash_count'] = url.count('/')
    features['query_count'] = min(url.count('?'), 2)
    features['equals_count'] = min(url.count('='), 3)
    features['underscore_count'] = url.count('_')
    features['ampersand_count'] = min(url.count('&'), 5)
    
    features['digit_ratio'] = sum(c.isdigit() for c in url) / max(1, len(url))
    features['at_symbol'] = 1 if '@' in url else 0
    features['subdomain_count'] = max(0, domain.count('.') - 1)
    
    # Entropy (higher entropy often correlates with randomized phishing/malware domains)
    import math
    if len(url) > 0:
        freqs = (url.count(c) / len(url) for c in set(url))
        features['url_entropy'] = -sum(p * math.log2(p) for p in freqs)
    else:
        features['url_entropy'] = 0.0
    
    # IP address instead of domain
    features['has_ip'] = 1 if re.match(r'\d+\.\d+\.\d+\.\d+', domain) else 0
    
    # URL Shorteners
    shorteners = r'bit\.ly|tinyurl\.com|goo\.gl|ow\.ly|t\.co|is\.gd'
    features['is_shortened'] = 1 if re.search(shorteners, domain, re.I) else 0

    # Structural Features
    features['is_https'] = 1 if parsed and parsed.scheme == 'https' else 0
    
    port_anomaly = 0
    if parsed:
        try:
            if parsed.port and parsed.port not in [80, 443]:
                port_anomaly = 1
        except ValueError:
            port_anomaly = 1
    features['port_anomaly'] = port_anomaly
    
    # Suspicious TLDs
    suspicious_tlds = r'\.(xyz|top|pw|cc|su|ru|tk|ml|ga|cf|gq)$'
    features['suspicious_tld'] = 1 if re.search(suspicious_tlds, domain, re.I) else 0

    # Keyword Features
    url_lower = url.lower()
    features['suspicious_keyword'] = 1 if any(kw in url_lower for kw in SUSPICIOUS_KEYWORDS) else 0

    # Novel Feature: Brand Impersonation Score
    features['brand_impersonation_score'] = get_brand_impersonation_score(domain)

    return features
