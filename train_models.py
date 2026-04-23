"""
ML Model Training and Comparison
Trains multiple models, compares performance, and saves the best model
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score, roc_curve, classification_report
)
import joblib
import os
import json
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Create directories
Path('saved_model').mkdir(exist_ok=True)
Path('results').mkdir(exist_ok=True)

# Load data
print("Loading data...")
df = pd.read_csv('data/heart.csv')

print(f"Dataset shape: {df.shape}")
print(f"Features: {df.columns.tolist()}")
print(f"Target distribution:\n{df.iloc[:, -1].value_counts()}")

# Prepare features and target
X = df.iloc[:, :-1]  # All columns except last
y = df.iloc[:, -1]   # Last column is target

# Convert multiclass target to binary (0: no disease, 1: disease present)
y = (y > 0).astype(int)

# Keep only numeric feature columns and convert coercible values
X = X.select_dtypes(include=[np.number])
X = X.apply(pd.to_numeric, errors='coerce')

feature_names = X.columns.tolist()

# Handle missing values
X = X.fillna(X.mean(numeric_only=True))

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("\n" + "="*60)
print("TRAINING MULTIPLE MODELS")
print("="*60)

# Dictionary to store models and results
models = {}
results = {}

# 1. Random Forest
print("\n1. Training Random Forest...")
rf_model = RandomForestClassifier(
    n_estimators=200,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1,
    class_weight='balanced'
)
rf_model.fit(X_train_scaled, y_train)
rf_pred = rf_model.predict(X_test_scaled)
rf_pred_proba = rf_model.predict_proba(X_test_scaled)[:, 1]

results['Random Forest'] = {
    'accuracy': accuracy_score(y_test, rf_pred),
    'precision': precision_score(y_test, rf_pred, zero_division=0),
    'recall': recall_score(y_test, rf_pred, zero_division=0),
    'f1': f1_score(y_test, rf_pred, zero_division=0),
    'roc_auc': roc_auc_score(y_test, rf_model.predict_proba(X_test_scaled)[:, 1]),
    'cross_val_score': cross_val_score(rf_model, X_train_scaled, y_train, cv=5, scoring='roc_auc').mean()
}
models['Random Forest'] = rf_model

# 2. Logistic Regression
print("2. Training Logistic Regression...")
lr_model = LogisticRegression(
    max_iter=10000,
    random_state=42,
    class_weight='balanced',
    solver='lbfgs'
)
lr_model.fit(X_train_scaled, y_train)
lr_pred = lr_model.predict(X_test_scaled)
lr_pred_proba = lr_model.predict_proba(X_test_scaled)[:, 1]

results['Logistic Regression'] = {
    'accuracy': accuracy_score(y_test, lr_pred),
    'precision': precision_score(y_test, lr_pred, zero_division=0),
    'recall': recall_score(y_test, lr_pred, zero_division=0),
    'f1': f1_score(y_test, lr_pred, zero_division=0),
    'roc_auc': roc_auc_score(y_test, lr_model.predict_proba(X_test_scaled)[:, 1]),
    'cross_val_score': cross_val_score(lr_model, X_train_scaled, y_train, cv=5, scoring='roc_auc').mean()
}
models['Logistic Regression'] = lr_model

# 3. Support Vector Machine
print("3. Training Support Vector Machine...")
svm_model = SVC(
    kernel='rbf',
    C=100,
    gamma='scale',
    probability=True,
    random_state=42,
    class_weight='balanced'
)
svm_model.fit(X_train_scaled, y_train)
svm_pred = svm_model.predict(X_test_scaled)
svm_pred_proba = svm_model.predict_proba(X_test_scaled)[:, 1]

results['SVM'] = {
    'accuracy': accuracy_score(y_test, svm_pred),
    'precision': precision_score(y_test, svm_pred, zero_division=0),
    'recall': recall_score(y_test, svm_pred, zero_division=0),
    'f1': f1_score(y_test, svm_pred, zero_division=0),
    'roc_auc': roc_auc_score(y_test, svm_model.predict_proba(X_test_scaled)[:, 1]),
    'cross_val_score': cross_val_score(svm_model, X_train_scaled, y_train, cv=5, scoring='roc_auc').mean()
}
models['SVM'] = svm_model

# Print results comparison
print("\n" + "="*60)
print("MODEL COMPARISON RESULTS")
print("="*60)

results_df = pd.DataFrame(results).T
print("\n", results_df)

# Select best model
best_model_name = results_df['roc_auc'].idxmax()
best_model = models[best_model_name]

print("\n" + "="*60)
print(f"✓ BEST MODEL: {best_model_name}")
print(f"  ROC-AUC Score: {results[best_model_name]['roc_auc']:.4f}")
print("="*60)

# Feature importance for best model
print("\nCalculating feature importance...")
if best_model_name == 'Random Forest':
    importances = best_model.feature_importances_
elif best_model_name == 'Logistic Regression':
    importances = np.abs(best_model.coef_[0])
else:  # SVM
    # For SVM, use permutation importance approximation
    importances = np.abs(best_model.coef_[0]) if hasattr(best_model, 'coef_') else np.ones(len(feature_names))

# Normalize importances to percentages
importances_pct = (importances / importances.sum() * 100).round(2)

feature_importance_dict = {
    feature_names[i]: float(importances_pct[i])
    for i in range(len(feature_names))
}
feature_importance_dict = dict(sorted(feature_importance_dict.items(), key=lambda x: x[1], reverse=True))

print("\nTop 10 Most Important Features:")
for i, (feature, importance) in enumerate(list(feature_importance_dict.items())[:10], 1):
    print(f"  {i}. {feature}: {importance:.2f}%")

# Save models
print("\nSaving models...")
joblib.dump(best_model, 'saved_model/model.pkl')
joblib.dump(scaler, 'saved_model/scaler.pkl')
joblib.dump(feature_importance_dict, 'saved_model/feature_importance.pkl')

# Save feature names
with open('saved_model/feature_names.json', 'w') as f:
    json.dump(feature_names, f)

# Save model metadata
metadata = {
    'model_name': best_model_name,
    'training_date': pd.Timestamp.now().isoformat(),
    'dataset_size': len(X),
    'train_size': len(X_train),
    'test_size': len(X_test),
    'features': feature_names,
    'feature_importance': feature_importance_dict,
    'performance': results[best_model_name],
    'all_models_performance': {k: v for k, v in results.items()},
    'feature_count': len(feature_names)
}

with open('saved_model/metadata.json', 'w') as f:
    json.dump(metadata, f, indent=2)

# Save results
results_df.to_csv('results/model_comparison.csv')
print("✓ Models saved successfully!")

# Classification Report
print("\n" + "="*60)
print("DETAILED CLASSIFICATION REPORT")
print("="*60)
print("\n", classification_report(y_test, best_model.predict(X_test_scaled)))

# Create visualization
print("\nCreating visualization...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 1. Model comparison
ax1 = axes[0, 0]
results_df.loc[:, ['accuracy', 'precision', 'recall', 'f1']].plot(kind='bar', ax=ax1)
ax1.set_title('Model Performance Comparison', fontsize=12, fontweight='bold')
ax1.set_ylabel('Score')
ax1.legend(loc='best')
ax1.grid(axis='y', alpha=0.3)

# 2. ROC-AUC comparison
ax2 = axes[0, 1]
roc_aucs = [results[m]['roc_auc'] for m in results.keys()]
ax2.bar(results.keys(), roc_aucs, color=['green' if m == best_model_name else 'blue' for m in results.keys()])
ax2.set_title('ROC-AUC Score Comparison', fontsize=12, fontweight='bold')
ax2.set_ylabel('ROC-AUC Score')
ax2.set_ylim([0, 1])
for i, v in enumerate(roc_aucs):
    ax2.text(i, v + 0.02, f'{v:.3f}', ha='center', fontweight='bold')

# 3. Feature importance
ax3 = axes[1, 0]
top_features = dict(list(feature_importance_dict.items())[:10])
ax3.barh(list(top_features.keys()), list(top_features.values()), color='steelblue')
ax3.set_title(f'Top 10 Feature Importance ({best_model_name})', fontsize=12, fontweight='bold')
ax3.set_xlabel('Importance (%)')

# 4. Confusion Matrix
from sklearn.metrics import confusion_matrix
cm = confusion_matrix(y_test, best_model.predict(X_test_scaled))
sns.heatmap(cm, annot=True, fmt='d', ax=axes[1, 1], cmap='Blues', cbar=False)
axes[1, 1].set_title(f'Confusion Matrix ({best_model_name})', fontsize=12, fontweight='bold')
axes[1, 1].set_ylabel('True Label')
axes[1, 1].set_xlabel('Predicted Label')

plt.tight_layout()
plt.savefig('results/model_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Visualization saved to results/model_analysis.png")

print("\n" + "="*60)
print("✓ MODEL TRAINING COMPLETE!")
print("="*60)
print(f"\nModel saved at: saved_model/model.pkl")
print(f"Scaler saved at: saved_model/scaler.pkl")
print(f"Feature importance saved at: saved_model/feature_importance.pkl")
print(f"Results summary saved to: results/model_comparison.csv")
