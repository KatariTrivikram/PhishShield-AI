import joblib
import json
import os
from src.features import extract_features
import pandas as pd

model_dir = 'models'
model_path = os.path.join(model_dir, 'primary_model.joblib')
artifact = joblib.load(model_path)
model = artifact['model']
feature_names = artifact['feature_names']

test_urls = [
    # New false positives
    'https://www.google.com/search?q=whatsapp+web&oq=&gs_lcrp=',
    'https://web.whatsapp.com/',
    'https://accounts.google.com/o/oauth2/auth/oauthchooseaccount?client_id=1046123&redirect_uri=https%3A%2F%2Fapp.example.com%2Fauth&response_type=code',
    # Original Phase 1
    'http://paypal-update.com/login',
    'http://192.168.1.100/secure/bank',
    'https://google.com',
    'https://github.com/dashboard',
    'https://g00gle.com/login'
]

results = []
for u in test_urls:
    feats = extract_features(u)
    # The model expects a DataFrame with the same columns used during training
    df_feats = pd.DataFrame([feats], columns=feature_names)
    
    if hasattr(model, 'predict_proba'):
        prob = model.predict_proba(df_feats)[0][1]
        is_phish = bool(prob >= 0.5)
        score = prob
    else:
        pred = model.predict(df_feats)[0]
        is_phish = bool(pred == 1)
        score = 1.0 if is_phish else 0.0
        
    print(f"URL: {u}\nScore: {score:.4f}\n")
