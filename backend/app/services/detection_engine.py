import os
import sys
import joblib
import pandas as pd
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

        # Convert to DataFrame to ensure correct order
        df_features = pd.DataFrame([features_dict], columns=self.feature_names)
        
        # Some missing features might be NaN if the extraction failed, fill with 0
        df_features = df_features.fillna(0)

        prob = float(self.model.predict_proba(df_features)[0][1])
        
        verdict = "safe"
        if prob > 0.7:
            verdict = "phishing"
        elif prob > 0.3:
            verdict = "suspicious"

        # Get top factors
        top_factors = []
        if hasattr(self.model, "feature_importances_"):
            importances = self.model.feature_importances_
            weighted_features = df_features.iloc[0].values * importances
            top_indices = weighted_features.argsort()[::-1][:3]
            for idx in top_indices:
                if weighted_features[idx] > 0:
                    top_factors.append({
                        "feature": self.feature_names[idx],
                        "value": float(features_dict.get(self.feature_names[idx], 0.0))
                    })

        return {
            "risk_score": round(prob, 3),
            "verdict": verdict,
            "top_factors": top_factors,
            "model_version": self.version
        }

# Singleton instance to be loaded at startup
engine = DetectionEngine()
