import joblib
import pandas as pd
import numpy as np
from features import extract_features

def main():
    try:
        artifact = joblib.load("models/primary_model.joblib")
        model = artifact['model']
        feature_names = artifact['feature_names']
    except FileNotFoundError:
        print("Model artifact not found. Please train first.")
        return

    test_urls = [
        "https://google.com",                       # Obvious legitimate
        "https://www.bankofamerica.com/login",      # Obvious legitimate
        "http://paypal-update-account-verify.info", # Obvious phishing
        "http://192.168.1.100/secure/login.php",    # Obvious phishing (IP)
        "https://g00gle.com/verify"                 # Tricky lookalike
    ]

    print("Sanity Test Results:\n")
    for url in test_urls:
        features = extract_features(url)
        # Convert to DataFrame to ensure correct column order based on feature_names
        df_features = pd.DataFrame([features], columns=feature_names)
        
        prob = model.predict_proba(df_features)[0][1] # Probability of class 1 (phishing)
        pred = "Phishing" if prob > 0.5 else "Legitimate"
        
        # Get top contributing features (for tree models, we can use feature importance)
        # Note: True local interpretability requires SHAP, but for a quick sanity check,
        # we can just list the highest absolute feature values weighted by global importance.
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
            weighted_features = np.array(df_features.iloc[0]) * importances
            top_indices = np.argsort(weighted_features)[::-1][:3]
            top_factors = [f"{feature_names[i]} ({features[feature_names[i]]:.2f})" for i in top_indices if weighted_features[i] > 0]
        else:
            top_factors = ["N/A"]

        print(f"URL: {url}")
        print(f"Prediction: {pred} (Risk Score: {prob:.2f})")
        print(f"Top Factors: {', '.join(top_factors)}")
        print("-" * 50)

if __name__ == "__main__":
    main()
