import os
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

def main():
    if not os.path.exists("models/primary_model.joblib"):
        print("Model not found. Please run train.py first.")
        return

    print("Loading model and test data...")
    artifact = joblib.load("models/primary_model.joblib")
    model = artifact['model']
    feature_names = artifact['feature_names']
    
    try:
        X_test = pd.read_csv("data/processed/X_test.csv")
        y_test = pd.read_csv("data/processed/y_test.csv")
    except FileNotFoundError:
        print("Test datasets not found. Please run train.py first.")
        return

    # Predictions
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    # Metrics
    metrics = {
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred),
        "Recall": recall_score(y_test, y_pred),
        "F1 Score": f1_score(y_test, y_pred),
        "ROC AUC": roc_auc_score(y_test, y_prob)
    }

    os.makedirs("models/evaluation_report", exist_ok=True)
    
    with open("models/evaluation_report/metrics.txt", "w") as f:
        for k, v in metrics.items():
            line = f"{k}: {v:.4f}"
            print(line)
            f.write(line + "\n")

    # Feature Importance
    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1]
        
        with open("models/evaluation_report/feature_importance.txt", "w") as f:
            f.write("Feature Importance Ranking:\n")
            print("\nTop 5 Feature Importances:")
            for i, idx in enumerate(indices):
                line = f"{i+1}. {feature_names[idx]}: {importances[idx]:.4f}"
                f.write(line + "\n")
                if i < 5:
                    print(line)

    # Text-based Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    cm_text = f"\nConfusion Matrix:\n[[True Negative (Legitimate), False Positive (Phishing)]\n [False Negative (Legitimate), True Positive (Phishing)]]\n{cm}\n"
    print(cm_text)
    
    with open("models/evaluation_report/confusion_matrix.txt", "w") as f:
        f.write(cm_text)
    print("\nEvaluation report saved to ml/models/evaluation_report/")

if __name__ == "__main__":
    main()
