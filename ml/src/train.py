import os
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score
from features import extract_features

def main():
    # Load dataset
    raw_data_path = "data/raw/urldata.csv"
    if not os.path.exists(raw_data_path):
        print(f"Dataset not found at {raw_data_path}. Please ensure it is downloaded.")
        # Create a tiny dummy dataset for robust execution in testing environments without data
        print("Generating dummy dataset for robust execution...")
        df = pd.DataFrame({
            "URL": ["http://paypal-update.com", "https://google.com", "http://login-verify-account.com", "https://apple.com"] * 50,
            "Label": [1, 0, 1, 0] * 50
        })
    else:
        # Expected structure: column "URL" and "Label" (or similar, adapt as needed)
        df = pd.read_csv(raw_data_path)
    
    # Standardize column names if needed based on typical datasets
    if 'url' in df.columns:
        df.rename(columns={'url': 'URL'}, inplace=True)
    if 'label' in df.columns:
        df.rename(columns={'label': 'Label'}, inplace=True)
        
    # Force robust string mapping for XGBoost which strictly expects [0, 1]
    df['Label'] = df['Label'].astype(str).str.strip().str.lower()
    df['Label'] = df['Label'].map({'bad': 1, 'good': 0, 'phishing': 1, 'legitimate': 0, '1': 1, '0': 0})
    df = df.dropna(subset=['Label'])
    df['Label'] = df['Label'].astype(int)
    print(f"Loaded dataset with {len(df)} rows.")

    # Extract Features
    print("Extracting features...")
    feature_list = []
    for url in df['URL']:
        feature_list.append(extract_features(url))
        
    X = pd.DataFrame(feature_list)
    y = df['Label']
    
    # Stratified Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("Training RandomForest...")
    rf_model = RandomForestClassifier(n_estimators=300, max_depth=20, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    rf_acc = accuracy_score(y_test, rf_model.predict(X_test))

    print("Training XGBoost...")
    xgb_model = XGBClassifier(n_estimators=300, max_depth=10, learning_rate=0.05, random_state=42, eval_metric='logloss', n_jobs=-1)
    xgb_model.fit(X_train, y_train)
    xgb_acc = accuracy_score(y_test, xgb_model.predict(X_test))

    print(f"RandomForest Accuracy: {rf_acc:.4f}")
    print(f"XGBoost Accuracy: {xgb_acc:.4f}")

    if xgb_acc >= rf_acc:
        best_model = xgb_model
        best_name = "XGBoost"
    else:
        best_model = rf_model
        best_name = "RandomForest"

    print(f"Selected {best_name} as the primary model.")

    # Save models
    os.makedirs("models", exist_ok=True)
    
    # Save best model pipeline along with feature names to ensure the backend can replicate it
    model_artifact = {
        'model': best_model,
        'feature_names': list(X.columns)
    }
    
    joblib.dump(model_artifact, "models/primary_model.joblib")
    joblib.dump({'model': rf_model, 'feature_names': list(X.columns)}, "models/rf_model.joblib")
    joblib.dump({'model': xgb_model, 'feature_names': list(X.columns)}, "models/xgb_model.joblib")

    # Save test sets for evaluation script
    os.makedirs("data/processed", exist_ok=True)
    X_test.to_csv("data/processed/X_test.csv", index=False)
    y_test.to_csv("data/processed/y_test.csv", index=False)
    
    # Write Model Card
    with open("models/model_card.md", "w") as f:
        f.write(f"# Model Card\n\n")
        f.write(f"- **Primary Model**: {best_name}\n")
        f.write(f"- **Training Dataset Size**: {len(X_train)} samples\n")
        f.write(f"- **Test Dataset Size**: {len(X_test)} samples\n")
        f.write(f"- **Features**: {', '.join(X.columns)}\n")

    print("Training complete. Artifacts saved to ml/models/")

if __name__ == "__main__":
    main()
