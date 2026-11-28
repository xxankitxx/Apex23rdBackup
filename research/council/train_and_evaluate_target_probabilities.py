import sys, os, json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Load dataset
df = pd.read_csv("research/council/trades_target_dataset.csv")

feature_cols = [
    "is_expiry_day", "delta_in", "iv_in", "entry_premium", "room_pct",
    "imp_rng", "imp_f", "fut_ofi60", "fut_tot_imb", "fut_micro",
    "rv15", "iv_rv", "pcr", "sigma15", "regime_ext", "vwap_str",
    "mv300", "abs_mv300", "bar1_body", "coherence_veto", "book_veto", "gex_veto"
]

X = df[feature_cols].copy()
# Fill any NaNs
X = X.fillna(X.median())

days = df["day"].unique()
print(f"Total unique trading days: {len(days)}")

# Leave-One-Day-Out Cross Validation for Binary Targets
targets = ["hit_10", "hit_20", "hit_30"]
prob_results = {t: np.zeros(len(df)) for t in targets}
feature_importances = {t: np.zeros(len(feature_cols)) for t in targets}

for t in targets:
    y = df[t].values
    for day in days:
        train_idx = df["day"] != day
        test_idx = df["day"] == day
        
        X_train, y_train = X[train_idx], y[train_idx]
        X_test, y_test = X[test_idx], y[test_idx]
        
        # Check if train has both classes
        if len(np.unique(y_train)) < 2:
            prob_results[t][test_idx] = np.mean(y_train)
            continue
            
        scaler = StandardScaler()
        X_train_sc = scaler.fit_transform(X_train)
        X_test_sc = scaler.transform(X_test)
        
        # Calibrated model: Logistic Regression with L2 regularization
        clf = LogisticRegression(C=0.5, solver="lbfgs", max_iter=1000, random_state=42)
        clf.fit(X_train_sc, y_train)
        
        preds = clf.predict_proba(X_test_sc)[:, 1]
        prob_results[t][test_idx] = preds
        feature_importances[t] += np.abs(clf.coef_[0]) / len(days)

# Attach probabilities to df
for t in targets:
    df[f"prob_{t}"] = prob_results[t]

# Evaluate binary performance
print("\n=== OUT-OF-FOLD TARGET PREDICTION METRICS (Leave-One-Day-Out) ===")
for t in targets:
    y_true = df[t].values
    y_prob = df[f"prob_{t}"].values
    auc = roc_auc_score(y_true, y_prob)
    brier = brier_score_loss(y_true, y_prob)
    base_rate = np.mean(y_true)
    print(f"Target: {t.upper():7s} | Base Rate: {base_rate*100:4.1f}% | ROC-AUC: {auc:.3f} | Brier Score: {brier:.4f}")

# Top Predictive Features for Each Target
print("\n=== TOP 5 PREDICTIVE ENTRY FEATURES FOR EACH TARGET ===")
for t in targets:
    imp = feature_importances[t]
    top_indices = np.argsort(imp)[::-1][:5]
    print(f"\nTarget: {t.upper()} (Top Drivers):")
    for rank, idx in enumerate(top_indices):
        print(f"  {rank+1}. {feature_cols[idx]:18s} (weight: {imp[idx]:.3f})")

# Multiclass Classification: Loser vs Small Winner vs Medium Winner vs Big Winner
cat_mapping = {"LOSER": 0, "SMALL_WINNER": 1, "MEDIUM_WINNER": 2, "BIG_WINNER": 3}
y_cat = df["category"].map(cat_mapping).values
cat_probs = np.zeros((len(df), 4))

for day in days:
    train_idx = df["day"] != day
    test_idx = df["day"] == day
    
    X_train, y_train = X[train_idx], y_cat[train_idx]
    X_test, y_test = X[test_idx], y_cat[test_idx]
    
    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)
    
    clf = LogisticRegression(C=0.5, solver="lbfgs", max_iter=1000, random_state=42)
    clf.fit(X_train_sc, y_train)
    
    probs = clf.predict_proba(X_test_sc)
    # Ensure correct columns if a class is missing in test day
    for c_idx, c_label in enumerate(clf.classes_):
        cat_probs[test_idx, c_label] = probs[:, c_idx]

for idx, cat in enumerate(["prob_loser", "prob_small_winner", "prob_medium_winner", "prob_big_winner"]):
    df[cat] = cat_probs[:, idx]

df["pred_category_idx"] = np.argmax(cat_probs, axis=1)
inv_cat_mapping = {v: k for k, v in cat_mapping.items()}
df["pred_category"] = df["pred_category_idx"].map(inv_cat_mapping)

# Confusion Matrix
cm = confusion_matrix(y_cat, df["pred_category_idx"])
print("\n=== MULTICLASS CONFUSION MATRIX (Out-of-Fold) ===")
print("Actual \\ Predicted | LOSER | SMALL_WIN | MED_WIN | BIG_WIN")
print("-" * 55)
for i, cat in enumerate(["LOSER", "SMALL_WINNER", "MEDIUM_WINNER", "BIG_WINNER"]):
    print(f"{cat:18s} | {cm[i][0]:5d} | {cm[i][1]:9d} | {cm[i][2]:7d} | {cm[i][3]:7d}")

# Save detailed trade predictions
output_cols = [
    "day", "trade_id", "book", "side", "entry_px", "peak_pct", "final_ret_pct",
    "category", "pred_category",
    "prob_hit_10", "prob_hit_20", "prob_hit_30",
    "prob_loser", "prob_small_winner", "prob_medium_winner", "prob_big_winner"
]
df[output_cols].to_csv("research/council/trade_target_probabilities.csv", index=False)
print("\nSaved trade-level probabilities to research/council/trade_target_probabilities.csv")
