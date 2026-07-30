from cachetools import TTLCache
import urllib.parse

# 6 hour TTL = 6 * 60 * 60 = 21600 seconds
# Max 10,000 items in memory to prevent OOM
_cache = TTLCache(maxsize=10000, ttl=21600)

def normalize_url(url: str) -> str:
    """Normalizes URL for consistent cache keys."""
    url = url.strip().lower()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    
    try:
        parsed = urllib.parse.urlparse(url)
        # Remove default ports, fragments, etc. to get a clean key
        netloc = parsed.netloc
        if netloc.endswith(':80') and parsed.scheme == 'http':
            netloc = netloc[:-3]
        elif netloc.endswith(':443') and parsed.scheme == 'https':
            netloc = netloc[:-4]
            
        key = f"{parsed.scheme}://{netloc}{parsed.path}"
        if parsed.query:
            key += f"?{parsed.query}"
        return key
    except Exception:
        return url

def get_cached_result(url: str):
    key = normalize_url(url)
    return _cache.get(key)

def set_cached_result(url: str, result: dict):
    key = normalize_url(url)
    _cache[key] = result
