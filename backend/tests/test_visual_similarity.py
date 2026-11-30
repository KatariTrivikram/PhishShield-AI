import pytest
import os
import json
from PIL import Image
from unittest.mock import patch
from app.services.visual_similarity import compare_screenshot
from app.models.db_models import SandboxResult

@pytest.fixture
def dummy_images(tmp_path):
    from PIL import ImageDraw
    # Create two images: one reference, one different
    ref_path = str(tmp_path / "ref.png")
    diff_path = str(tmp_path / "diff.png")
    
    # Reference image (solid red with a black circle)
    img_ref = Image.new('RGB', (100, 100), color = 'red')
    draw_ref = ImageDraw.Draw(img_ref)
    draw_ref.ellipse((25, 25, 75, 75), fill='black')
    img_ref.save(ref_path)
    
    # Different image (solid blue with diagonal stripes)
    img_diff = Image.new('RGB', (100, 100), color = 'blue')
    draw_diff = ImageDraw.Draw(img_diff)
    for i in range(0, 100, 10):
        draw_diff.line((0, i, 100, i), fill='white', width=2)
    img_diff.save(diff_path)
    
    import imagehash
    ref_hash = str(imagehash.phash(img_ref))
    
    return {
        "ref_path": ref_path,
        "diff_path": diff_path,
        "ref_hash": ref_hash
    }

def test_visual_similarity_match(dummy_images):
    mock_config = {
        "dummy_brand": {
            "hash": dummy_images["ref_hash"],
            "legitimate_domains": ["dummy.com"]
        }
    }
    
    with patch("app.services.visual_similarity.get_hashes_config", return_value=mock_config):
        # Test comparing with itself (should be 1.0 similarity)
        result = compare_screenshot(dummy_images["ref_path"])
        assert result["matched_brand"] == "dummy_brand"
        assert result["similarity_score"] == 1.0
        assert "dummy.com" in result["legitimate_domains"]

def test_visual_similarity_no_match(dummy_images):
    mock_config = {
        "dummy_brand": {
            "hash": dummy_images["ref_hash"],
            "legitimate_domains": ["dummy.com"]
        }
    }
    
    with patch("app.services.visual_similarity.get_hashes_config", return_value=mock_config):
        # Test comparing with different image
        result = compare_screenshot(dummy_images["diff_path"])
        assert result["matched_brand"] is None
        assert result["similarity_score"] is None

def test_domain_mismatch_impersonation_logic():
    # Test the DB model property
    
    # Case 1: Legitimate domain
    sr_legit = SandboxResult(
        final_url="https://dummy.com/login",
        matched_brand="dummy_brand"
    )
    
    # Case 2: Impersonating domain
    sr_fake = SandboxResult(
        final_url="https://evil-phish.com/login",
        matched_brand="dummy_brand"
    )
    
    mock_config = {
        "dummy_brand": {
            "hash": "dummyhash",
            "legitimate_domains": ["dummy.com"]
        }
    }
    
    with patch("app.services.visual_similarity.get_hashes_config", return_value=mock_config):
        assert sr_legit.brand_impersonation_detected is False
        assert sr_fake.brand_impersonation_detected is True
