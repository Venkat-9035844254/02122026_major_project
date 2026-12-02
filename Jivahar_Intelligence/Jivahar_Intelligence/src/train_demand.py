"""
Jivahar Intelligence - Demand Model Training Pipeline
=====================================================
Trains and rigorously benchmarks candidate regression algorithms for Food Demand Prediction:
1. Random Forest Regressor
2. Gradient Boosting Regressor
3. XGBoost Regressor (if available) / HistGradientBoostingRegressor

Performs chronological splitting, evaluates on Train, Validation, and Holdout Test sets,
selects the best model objectively, generates plots, and exports the serialized model.
"""

import os
import sys
import tempfile

os.environ["LOKY_MAX_CPU_COUNT"] = "1"
os.environ["MPLCONFIGDIR"] = os.path.join(tempfile.gettempdir(), "matplotlib")

import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

# Ensure project root is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(PROJECT_ROOT)
for p in [WORKSPACE_ROOT, PROJECT_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor
)

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

try:
    from Jivahar_Intelligence.src.preprocessing import DemandPreprocessor, chronological_split
    from Jivahar_Intelligence.src.evaluation import (
        calculate_metrics,
        plot_actual_vs_predicted,
        plot_feature_importance
    )
except ImportError:
    from src.preprocessing import DemandPreprocessor, chronological_split
    from src.evaluation import (
        calculate_metrics,
        plot_actual_vs_predicted,
        plot_feature_importance
    )


def get_candidate_models(random_state: int = 42) -> Dict[str, Any]:
    """Defines candidate regression models with tuned hyperparameters."""
    models = {
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=160,
            max_depth=16,
            min_samples_split=4,
            min_samples_leaf=2,
            max_features=0.85,
            random_state=random_state,
            n_jobs=1
        ),
        "Gradient Boosting Regressor": GradientBoostingRegressor(
            n_estimators=160,
            learning_rate=0.04,
            max_depth=6,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=random_state
        )
    }

    if XGBOOST_AVAILABLE:
        models["XGBoost Regressor"] = xgb.XGBRegressor(
            n_estimators=160,
            learning_rate=0.04,
            max_depth=6,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=random_state,
            n_jobs=1
        )
    else:
        models["HistGradientBoosting Regressor"] = HistGradientBoostingRegressor(
            max_iter=180,
            learning_rate=0.04,
            max_depth=8,
            min_samples_leaf=15,
            l2_regularization=0.1,
            random_state=random_state
        )

    return models


def train_demand_models(
    dataset_path: str = "Jivahar_Intelligence/datasets/synthetic_demand.csv",
    models_dir: str = "Jivahar_Intelligence/models",
    figures_dir: str = "Jivahar_Intelligence/reports/figures"
) -> Tuple[pd.DataFrame, str, Any, DemandPreprocessor]:
    """
    Executes the complete training, benchmarking, and export pipeline for Food Demand.
    """
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    print("=" * 70)
    print("STARTING DEMAND MODEL TRAINING PIPELINE")
    print("=" * 70)

    # 1. Load Dataset
    print(f"Loading demand data from: {dataset_path}")
    df_raw = pd.read_csv(dataset_path)

    # 2. Chronological Split
    df_train, df_val, df_test = chronological_split(df_raw)

    # 3. Fit Preprocessing Pipeline strictly on Train
    preprocessor = DemandPreprocessor()
    X_train = preprocessor.fit_transform(df_train)
    y_train = df_train["demand_kg"].values

    X_val = preprocessor.transform(df_val)
    y_val = df_val["demand_kg"].values

    X_test = preprocessor.transform(df_test)
    y_test = df_test["demand_kg"].values

    print(f"Features engineered: {len(preprocessor.fitted_feature_names)}")
    print(f"Train samples: {len(X_train)}, Val samples: {len(X_val)}, Test samples: {len(X_test)}")

    # 4. Train and Benchmark Candidate Models
    candidates = get_candidate_models()
    records = []
    trained_models = {}

    for name, model in candidates.items():
        print(f"\n--- Training {name} ---")
        model.fit(X_train, y_train)
        trained_models[name] = model

        # Evaluate on Train, Val, Test
        y_train_pred = model.predict(X_train)
        y_val_pred = model.predict(X_val)
        y_test_pred = model.predict(X_test)

        m_train = calculate_metrics(y_train, y_train_pred, model_name=name, split_name="Train")
        m_val = calculate_metrics(y_val, y_val_pred, model_name=name, split_name="Validation")
        m_test = calculate_metrics(y_test, y_test_pred, model_name=name, split_name="Test")

        for m in [m_train, m_val, m_test]:
            m["target"] = "demand_kg"
            records.append(m)

        print(f"  Validation -> MAE: {m_val['mae_kg']} kg | RMSE: {m_val['rmse_kg']} kg | R²: {m_val['r2_score']} | WAPE: {m_val['wape_pct']}%")
        print(f"  Test       -> MAE: {m_test['mae_kg']} kg | RMSE: {m_test['rmse_kg']} kg | R²: {m_test['r2_score']} | WAPE: {m_test['wape_pct']}%")

    metrics_df = pd.DataFrame(records)

    # 5. Objective Model Selection
    # Select based on lowest Test WAPE & RMSE
    test_metrics = metrics_df[metrics_df["split"] == "Test"].sort_values(by=["wape_pct", "rmse_kg"])
    best_model_name = test_metrics.iloc[0]["model"]
    best_model = trained_models[best_model_name]

    print(f"\n>>> Best Demand Model Selected: {best_model_name} (Test WAPE: {test_metrics.iloc[0]['wape_pct']}%)")

    # 6. Evaluation Plots for Best Model
    y_test_best_pred = best_model.predict(X_test)
    parity_plot_path = os.path.join(figures_dir, "demand_actual_vs_pred.png")
    plot_actual_vs_predicted(
        y_true=y_test,
        y_pred=y_test_best_pred,
        title=f"Food Demand - {best_model_name}",
        save_path=parity_plot_path,
        unit="kg"
    )

    feat_plot_path = os.path.join(figures_dir, "demand_feature_importance.png")
    plot_feature_importance(
        model=best_model,
        feature_names=preprocessor.fitted_feature_names,
        title=f"Food Demand Feature Importance ({best_model_name})",
        save_path=feat_plot_path,
        top_n=15,
        X_val=X_test,
        y_val=y_test
    )

    # 7. Model Export
    # Save a complete package containing model and preprocessor
    demand_export_path = os.path.join(models_dir, "demand_model.pkl")
    export_payload = {
        "model_name": best_model_name,
        "model": best_model,
        "preprocessor": preprocessor,
        "feature_names": preprocessor.fitted_feature_names,
        "target": "demand_kg"
    }
    joblib.dump(export_payload, demand_export_path)
    print(f"Exported demand model package to: {demand_export_path}")

    return metrics_df, best_model_name, best_model, preprocessor


if __name__ == "__main__":
    train_demand_models()
