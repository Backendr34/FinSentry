"""
XGBoost Credit Risk ML Model Training
======================================
Trains a regression model on synthetic credit data and saves to credit_model.pkl.
Run once: python ml/train_model.py
"""
import os
import numpy as np
import pandas as pd
import joblib
from pathlib import Path


def generate_synthetic_data(n_samples: int = 2000) -> pd.DataFrame:
    """
    Generate synthetic credit dataset for training.
    Features mirror the feature vector in risk_scorer._build_features().
    Target: credit_score (0-100).
    """
    np.random.seed(42)

    # ── Feature distributions ──
    de_ratio          = np.random.uniform(0.1, 5.0, n_samples)    # Debt/Equity
    current_ratio     = np.random.uniform(0.5, 4.0, n_samples)    # Current ratio
    interest_coverage = np.random.uniform(0.5, 8.0, n_samples)    # ICR
    net_margin        = np.random.uniform(-0.05, 0.30, n_samples)  # Net profit margin
    asset_turnover    = np.random.uniform(0.1, 1.5, n_samples)    # Revenue / Assets
    leverage          = np.random.uniform(0.1, 0.9, n_samples)    # Liab / Assets
    ltv_ratio         = np.random.uniform(0.3, 1.0, n_samples)    # Loan-to-Value

    # ── Target: rule-based score with noise ──
    score = (
        (5 - de_ratio)          * 8   +
        (current_ratio - 1)     * 10  +
        (interest_coverage - 1) * 6   +
        net_margin              * 80  +
        asset_turnover          * 15  -
        leverage                * 20  -
        (ltv_ratio - 0.5)       * 25  +
        40  # base
    )
    score = np.clip(score + np.random.normal(0, 5, n_samples), 0, 100)

    df = pd.DataFrame({
        "de_ratio":          de_ratio,
        "current_ratio":     current_ratio,
        "interest_coverage": interest_coverage,
        "net_margin":        net_margin,
        "asset_turnover":    asset_turnover,
        "leverage":          leverage,
        "ltv_ratio":         ltv_ratio,
        "credit_score":      score,
    })
    return df


def train_and_save():
    from xgboost import XGBRegressor
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_absolute_error, r2_score

    print("Generating synthetic training data…")
    df = generate_synthetic_data(2000)

    feature_cols = [c for c in df.columns if c != "credit_score"]
    X = df[feature_cols].values
    y = df["credit_score"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training XGBoost model…")
    model = XGBRegressor(
        n_estimators=300,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        verbosity=0,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae   = mean_absolute_error(y_test, preds)
    r2    = r2_score(y_test, preds)
    print(f"Test MAE: {mae:.2f}  |  R²: {r2:.4f}")

    # Save model
    out_path = Path(__file__).parent / "credit_model.pkl"
    joblib.dump(model, out_path)
    print(f"Model saved to {out_path}")


if __name__ == "__main__":
    train_and_save()
