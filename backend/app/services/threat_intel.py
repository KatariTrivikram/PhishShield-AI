import os
import httpx
from typing import Dict, Any

import logging
from dotenv import load_dotenv

load_dotenv()
GOOGLE_SAFE_BROWSING_API_KEY = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY")
VIRUSTOTAL_API_KEY = os.getenv("VIRUSTOTAL_API_KEY")

async def check_safe_browsing(url: str) -> str:
    if not GOOGLE_SAFE_BROWSING_API_KEY:
        return "unknown"
    
    api_url = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={GOOGLE_SAFE_BROWSING_API_KEY}"
    payload = {
        "client": {"clientId": "phishshield-ai", "clientVersion": "1.0"},
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}]
        }
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(api_url, json=payload, timeout=2.0)
            if response.status_code == 200:
                data = response.json()
                if "matches" in data and len(data["matches"]) > 0:
                    return "phishing"
            return "safe"
    except Exception:
        return "unknown"

async def check_virustotal(url: str) -> str:
    if not VIRUSTOTAL_API_KEY:
        return "unknown"
        
    # VT uses base64 URL-safe encoding for the ID
    import base64
    url_id = base64.urlsafe_b64encode(url.encode()).decode().strip("=")
    api_url = f"https://www.virustotal.com/api/v3/urls/{url_id}"
    
    headers = {
        "x-apikey": VIRUSTOTAL_API_KEY
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url, headers=headers, timeout=2.0)
            if response.status_code == 200:
                stats = response.json().get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                malicious = stats.get("malicious", 0)
                suspicious = stats.get("suspicious", 0)
                
                if malicious > 2:
                    return "phishing"
                elif malicious > 0 or suspicious > 0:
                    return "suspicious"
            return "safe"
    except Exception:
        return "unknown"

async def check_threat_intel(url: str) -> Dict[str, str]:
    """
    Checks multiple threat intel sources asynchronously.
    Does not block for long; times out quickly.
    """
    # In a real scenario, use asyncio.gather to run these in parallel.
    # We do it sequentially here for simplicity, or gather if we want true parallel.
    import asyncio
    vt_task = asyncio.create_task(check_virustotal(url))
    sb_task = asyncio.create_task(check_safe_browsing(url))
    
    vt_res, sb_res = await asyncio.gather(vt_task, sb_task)
    
    # Combined logic
    final_verdict = "safe"
    if "phishing" in [vt_res, sb_res]:
        final_verdict = "phishing"
    elif "suspicious" in [vt_res, sb_res]:
        final_verdict = "suspicious"
    
    return {
        "virustotal": vt_res,
        "safe_browsing": sb_res,
        "combined_intel_verdict": final_verdict
    }
