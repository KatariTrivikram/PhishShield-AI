import difflib
import logging
from app.services.sandbox import detonate_url

logger = logging.getLogger(__name__)

# Identity A: Standard Chrome/Windows (mimics a real user)
IDENTITY_A_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"

# Identity B: Googlebot (mimics a crawler)
IDENTITY_B_UA = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

def detect_cloaking(url: str) -> dict:
    """
    Visits a URL with multiple identities to detect cloaking.
    """
    logger.info(f"Running cloaking detection for {url}")
    
    # Run Identity A
    result_a = detonate_url(url, user_agent=IDENTITY_A_UA)
    
    # Run Identity B
    result_b = detonate_url(url, user_agent=IDENTITY_B_UA)
    
    identities_results = {
        "identity_a_standard": {
            "user_agent": IDENTITY_A_UA,
            "final_url": result_a.get("final_url"),
            "page_title": result_a.get("page_title"),
            "page_text_excerpt": result_a.get("page_text_excerpt"),
            "status": result_a.get("status")
        },
        "identity_b_crawler": {
            "user_agent": IDENTITY_B_UA,
            "final_url": result_b.get("final_url"),
            "page_title": result_b.get("page_title"),
            "page_text_excerpt": result_b.get("page_text_excerpt"),
            "status": result_b.get("status")
        }
    }
    
    # If both failed to reach the site, we can't reliably detect cloaking
    if result_a.get("status") != "success" and result_b.get("status") != "success":
        return {
            "cloaking_detected": False,
            "similarity_score": 0.0,
            "difference_reason": "Both identities failed to load the page",
            "identity_results": identities_results
        }
        
    # Compare final URLs
    url_a = result_a.get("final_url") or ""
    url_b = result_b.get("final_url") or ""
    
    if url_a != url_b:
        return {
            "cloaking_detected": True,
            "similarity_score": 0.0,
            "difference_reason": f"Identity A redirected to {url_a}, but Identity B redirected to {url_b}",
            "identity_results": identities_results
        }
        
    # Compare text excerpts
    text_a = result_a.get("page_text_excerpt") or ""
    text_b = result_b.get("page_text_excerpt") or ""
    
    similarity_score = difflib.SequenceMatcher(None, text_a, text_b).ratio()
    
    # Threshold for text similarity
    # If pages are more than 30% different, we consider it cloaking
    TEXT_SIMILARITY_THRESHOLD = 0.70
    
    if similarity_score < TEXT_SIMILARITY_THRESHOLD:
        return {
            "cloaking_detected": True,
            "similarity_score": round(similarity_score, 4),
            "difference_reason": f"Identity A received significantly different page content than Identity B (Similarity: {similarity_score:.2f})",
            "identity_results": identities_results
        }
        
    return {
        "cloaking_detected": False,
        "similarity_score": round(similarity_score, 4),
        "difference_reason": None,
        "identity_results": identities_results
    }
