import os
import json
import imagehash
from PIL import Image

def generate_hashes():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ref_file = os.path.join(base_dir, "brand_references.json")
    img_dir = os.path.join(base_dir, "brand_references")
    out_file = os.path.join(base_dir, "brand_hashes.json")
    
    if not os.path.exists(ref_file):
        print(f"Error: {ref_file} not found.")
        return
        
    with open(ref_file, "r", encoding="utf-8") as f:
        config = json.load(f)
        
    hashes = {}
    for brand, data in config.items():
        filename = data.get("filename")
        if not filename:
            continue
            
        img_path = os.path.join(img_dir, filename)
        if not os.path.exists(img_path):
            print(f"Warning: Image {img_path} not found for brand {brand}. Skipping.")
            continue
            
        try:
            img = Image.open(img_path).convert('RGB')
            from PIL import ImageOps
            inv = ImageOps.invert(img)
            bbox = inv.getbbox()
            if bbox:
                img = img.crop(bbox)
            # Use perceptual hash (phash) for robust comparison
            # The hash is converted to string for JSON serialization
            ph = str(imagehash.phash(img))
            hashes[brand] = {
                "hash": ph,
                "legitimate_domains": data.get("legitimate_domains", [])
            }
            print(f"Computed hash for {brand}: {ph}")
        except Exception as e:
            print(f"Error processing {img_path}: {e}")
            
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=4)
    print(f"Saved {len(hashes)} hashes to {out_file}")

if __name__ == "__main__":
    generate_hashes()
