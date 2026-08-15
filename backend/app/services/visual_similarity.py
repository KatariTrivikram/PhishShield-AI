import os
import json
import imagehash
from PIL import Image

def get_hashes_config():
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    hash_file = os.path.join(base_dir, "brand_hashes.json")
    if not os.path.exists(hash_file):
        return {}
    with open(hash_file, "r", encoding="utf-8") as f:
        return json.load(f)

def compare_screenshot(screenshot_path: str) -> dict:
    """
    Computes perceptual hash of the screenshot and compares against brand references.
    Returns:
    {
        "matched_brand": str or None,
        "similarity_score": float or None,
        "legitimate_domains": list
    }
    """
    if not os.path.exists(screenshot_path):
        return {"matched_brand": None, "similarity_score": None, "legitimate_domains": []}
        
    config = get_hashes_config()
    if not config:
        return {"matched_brand": None, "similarity_score": None, "legitimate_domains": []}
        
    try:
        img = Image.open(screenshot_path).convert('RGB')
        
        # Crop out solid white background to prevent perceptual hash distortion
        from PIL import ImageOps
        inv = ImageOps.invert(img)
        bbox = inv.getbbox()
        if bbox:
            img = img.crop(bbox)
            
        input_hash = imagehash.phash(img)
    except Exception as e:
        return {"matched_brand": None, "similarity_score": None, "legitimate_domains": []}
        
    best_match = None
    best_score = 0.0
    best_domains = []
    
    # imagehash is 64-bit (8x8) for phash. Max distance is 64.
    max_dist = 64.0
    
    # Threshold for declaring a match (e.g. 0.8 => 80% similar => distance <= 12)
    # 0.8 is usually a sensible threshold for perceptual hashing on similar pages
    MATCH_THRESHOLD = 0.80
    
    for brand, data in config.items():
        ref_hash_str = data.get("hash")
        if not ref_hash_str:
            continue
            
        ref_hash = imagehash.hex_to_hash(ref_hash_str)
        # Compute hamming distance
        distance = input_hash - ref_hash
        # Convert to similarity score (0 to 1)
        similarity = 1.0 - (distance / max_dist)
        
        if similarity > best_score:
            best_score = similarity
            best_match = brand
            best_domains = data.get("legitimate_domains", [])
            
    if best_match and best_score >= MATCH_THRESHOLD:
        return {
            "matched_brand": best_match,
            "similarity_score": round(best_score, 4),
            "legitimate_domains": best_domains
        }
        
    return {"matched_brand": None, "similarity_score": None, "legitimate_domains": []}
