# src/model_training.py
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report
from sklearn.preprocessing import StandardScaler
import os
import pandas as pd
from src.data_preprocessing import prepare_for_training


def train_and_save(data_csv='data/preprocessed_leads.csv', 
                   model_out='models/lead_model.joblib',
                   scaler_out='models/scaler.joblib', 
                   feature_out='models/feature_cols.joblib'):
    """
    Train Random Forest model for lead scoring and save artifacts
    """
    print("=" * 60)
    print("TRAINING LEAD SCORING MODEL")
    print("=" * 60)
    
    # Create models directory
    os.makedirs(os.path.dirname(model_out), exist_ok=True)
    
    # Load and prepare data
    print("\n1. Loading data...")
    X, y, feature_cols = prepare_for_training(data_csv)
    print(f"   Features: {len(feature_cols)}")
    print(f"   Samples: {len(X)}")
    print(f"   Conversion rate: {y.mean():.2%}")
    
    # Scale features
    print("\n2. Scaling features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Split data
    print("\n3. Splitting data (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   Training samples: {len(X_train)}")
    print(f"   Testing samples: {len(X_test)}")
    
    # Train model
    print("\n4. Training Random Forest...")
    model = RandomForestClassifier(
        n_estimators=200, 
        max_depth=10,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    print("\n5. Evaluating model...")
    train_preds = model.predict(X_train)
    train_probs = model.predict_proba(X_train)[:, 1]
    test_preds = model.predict(X_test)
    test_probs = model.predict_proba(X_test)[:, 1]
    
    train_acc = accuracy_score(y_train, train_preds)
    train_auc = roc_auc_score(y_train, train_probs)
    test_acc = accuracy_score(y_test, test_preds)
    test_auc = roc_auc_score(y_test, test_probs)
    
    print(f"\n   Training Metrics:")
    print(f"   - Accuracy: {train_acc:.4f}")
    print(f"   - ROC-AUC:  {train_auc:.4f}")
    print(f"\n   Testing Metrics:")
    print(f"   - Accuracy: {test_acc:.4f}")
    print(f"   - ROC-AUC:  {test_auc:.4f}")
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\n   Top 5 Features:")
    for idx, row in feature_importance.head(5).iterrows():
        print(f"   - {row['feature']}: {row['importance']:.4f}")
    
    # Save artifacts
    print("\n6. Saving artifacts...")
    joblib.dump(model, model_out)
    joblib.dump(scaler, scaler_out)
    joblib.dump(feature_cols, feature_out)
    
    # Save metrics
    metrics_df = pd.DataFrame({
        'metric': ['train_accuracy', 'train_auc', 'test_accuracy', 'test_auc'],
        'value': [train_acc, train_auc, test_acc, test_auc]
    })
    metrics_df.to_csv('models/metrics.csv', index=False)
    
    # Save feature importance
    feature_importance.to_csv('models/feature_importance.csv', index=False)
    
    print(f"   ✓ Model saved to {model_out}")
    print(f"   ✓ Scaler saved to {scaler_out}")
    print(f"   ✓ Features saved to {feature_out}")
    print(f"   ✓ Metrics saved to models/metrics.csv")
    print(f"   ✓ Feature importance saved to models/feature_importance.csv")
    
    print("\n" + "=" * 60)
    print("TRAINING COMPLETE")
    print("=" * 60 + "\n")
    
    return model, scaler, feature_cols


if __name__ == '__main__':
    train_and_save()