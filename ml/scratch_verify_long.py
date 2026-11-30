import joblib
import pandas as pd
import os
from src.features import extract_features

model_dir = 'models'
model_path = os.path.join(model_dir, 'primary_model.joblib')
artifact = joblib.load(model_path)
model = artifact['model']
feature_names = artifact['feature_names']

long_phishing_url = 'http://verify-account-secure-login.verify-account-secure-login.verify-account-secure-login.verify-account-secure-login.com/login/verify-account-secure-login/update/account?token=abcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyzabcdefghijklmnopqrstuvwxyz'

print(f"Testing extremely long obfuscated phishing URL ({len(long_phishing_url)} chars)...")
print(f"URL: {long_phishing_url}")

feats = extract_features(long_phishing_url)
df_feats = pd.DataFrame([feats], columns=feature_names)

if hasattr(model, 'predict_proba'):
    prob = model.predict_proba(df_feats)[0][1]
    is_phish = bool(prob >= 0.5)
    score = prob
else:
    pred = model.predict(df_feats)[0]
    is_phish = bool(pred == 1)
    score = 1.0 if is_phish else 0.0
    
print(f"Score: {score:.4f} -> {'PHISHING' if is_phish else 'SAFE'}")
