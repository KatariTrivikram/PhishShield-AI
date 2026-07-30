import os
import sys
import joblib
from typing import Dict, Any

# Append ml/src to sys.path to reuse features.py cleanly without duplicating code.
# This choice keeps the monorepo DRY during Phase 2. We can refactor into a shared package later if needed.
ML_SRC_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../ml/src"))
if ML_SRC_PATH not in sys.path:
    sys.path.append(ML_SRC_PATH)

try:
    from features import extract_features
except ImportError:
    # Fallback/stub if ml directory isn't accessible
    def extract_features(url): return {}

class DetectionEngine:
    def __init__(self):
        self.model = None
        self.feature_names = []
        self.version = "1.0.0"

    def load_model(self):
        """Loads the primary model artifact ONCE."""
        model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../ml/models/primary_model.joblib"))
        if os.path.exists(model_path):
            artifact = joblib.load(model_path)
            self.model = artifact['model']
            self.feature_names = artifact['feature_names']
        else:
            print(f"Warning: Model not found at {model_path}. Using fallback.")

    def score_url(self, url: str) -> Dict[str, Any]:
        features_dict = extract_features(url)
        
        # If model failed to load, return safe fallback
        if not self.model or not self.feature_names:
            return {
                "risk_score": 0.0,
                "verdict": "safe",
                "top_factors": [{"feature": "model_missing", "value": 0.0}],
                "model_version": self.version
            }

        # Convert to 2D list to ensure correct order (bypassing pandas DLL block)
        feature_values = []
        for name in self.feature_names:
            val = features_dict.get(name, 0.0)
            if val is None or str(val).lower() == 'nan':
                val = 0.0
            feature_values.append(float(val))

        # Pass as a 2D array (list of lists)
        prob = float(self.model.predict_proba([feature_values])[0][1])
        
        verdict = "safe"
        if prob > 0.7:
            verdict = "phishing"
        elif prob > 0.3:
            verdict = "suspicious"

        # Get top factors
        top_factors = []
        if hasattr(self.model, "feature_importances_"):
            importances = self.model.feature_importances_
            
            # Calculate weighted features using raw lists
            weighted_features = [val * imp for val, imp in zip(feature_values, importances)]
            
            # Sort indices by weighted value descending
            top_indices = sorted(range(len(weighted_features)), key=lambda i: weighted_features[i], reverse=True)[:3]
            
            for idx in top_indices:
                if weighted_features[idx] > 0:
                    top_factors.append({
                        "feature": self.feature_names[idx],
                        "value": float(feature_values[idx])
                    })

        return {
            "risk_score": round(prob, 3),
            "verdict": verdict,
            "top_factors": top_factors,
            "model_version": self.version
        }

# Singleton instance to be loaded at startup
engine = DetectionEngine()
