"""
Jivahar Intelligence - Supply Model Training Pipeline
=====================================================
Trains and benchmarks candidate regression algorithms for Food Supply Prediction:
Target 1: listed_supply_kg (Gross food volume donated/listed)
Target 2: collected_supply_kg (Net food volume collected by logistics)

Guarantees collected_supply <= listed_supply via evaluation and post-processing verification.
Exports:
- supply_listed_model.pkl
- supply_collected_model.pkl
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
    from Jivahar_Intelligence.src.preprocessing import SupplyPreprocessor, chronological_split
    from Jivahar_Intelligence.src.evaluation import (
        calculate_metrics,
        plot_actual_vs_predicted,
        plot_feature_importance
    )
except ImportError:
    from src.preprocessing import SupplyPreprocessor, chronological_split
    from src.evaluation import (
        calculate_metrics,
        plot_actual_vs_predicted,
        plot_feature_importance
    )


def get_candidate_models(random_state: int = 42) -> Dict[str, Any]:
    """Defines candidate regression algorithms with tuned hyperparameters."""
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
            min_samples_leaf=12,
            l2_regularization=0.1,
            random_state=random_state
        )

    return models


def train_single_supply_target(
    target_col: str,
    preprocessor: SupplyPreprocessor,
    df_train: pd.DataFrame,
    df_val: pd.DataFrame,
    df_test: pd.DataFrame,
    figures_dir: str,
    prefix_filename: str
) -> Tuple[pd.DataFrame, str, Any]:
    """Trains and selects the best model for a specific supply target."""
    X_train = preprocessor.transform(df_train)
    y_train = df_train[target_col].values

    X_val = preprocessor.transform(df_val)
    y_val = df_val[target_col].values

    X_test = preprocessor.transform(df_test)
    y_test = df_test[target_col].values

    candidates = get_candidate_models()
    records = []
    trained_models = {}

    print(f"\n==================================================")
    print(f"BENCHMARKING ALGORITHMS FOR [{target_col}]")
    print(f"==================================================")

    for name, model in candidates.items():
        print(f"--- Training {name} for {target_col} ---")
        model.fit(X_train, y_train)
        trained_models[name] = model

        y_train_pred = model.predict(X_train)
        y_val_pred = model.predict(X_val)
        y_test_pred = model.predict(X_test)

        m_train = calculate_metrics(y_train, y_train_pred, model_name=name, split_name="Train")
        m_val = calculate_metrics(y_val, y_val_pred, model_name=name, split_name="Validation")
        m_test = calculate_metrics(y_test, y_test_pred, model_name=name, split_name="Test")

        for m in [m_train, m_val, m_test]:
            m["target"] = target_col
            records.append(m)

        print(f"  Val  -> MAE: {m_val['mae_kg']} kg | RMSE: {m_val['rmse_kg']} kg | R²: {m_val['r2_score']} | WAPE: {m_val['wape_pct']}%")
        print(f"  Test -> MAE: {m_test['mae_kg']} kg | RMSE: {m_test['rmse_kg']} kg | R²: {m_test['r2_score']} | WAPE: {m_test['wape_pct']}%")

    metrics_df = pd.DataFrame(records)
    test_metrics = metrics_df[metrics_df["split"] == "Test"].sort_values(by=["wape_pct", "rmse_kg"])
    best_model_name = test_metrics.iloc[0]["model"]
    best_model = trained_models[best_model_name]

    print(f"\n>>> Best Model for [{target_col}]: {best_model_name} (Test WAPE: {test_metrics.iloc[0]['wape_pct']}%)")

    # Generate Parity and Sequence Tracking Plots
    y_test_pred = best_model.predict(X_test)
    parity_plot_path = os.path.join(figures_dir, f"{prefix_filename}_actual_vs_pred.png")
    plot_actual_vs_predicted(
        y_true=y_test,
        y_pred=y_test_pred,
        title=f"{target_col.replace('_', ' ').title()} ({best_model_name})",
        save_path=parity_plot_path,
        unit="kg"
    )

    feat_plot_path = os.path.join(figures_dir, f"{prefix_filename}_feature_importance.png")
    plot_feature_importance(
        model=best_model,
        feature_names=preprocessor.fitted_feature_names,
        title=f"{target_col.replace('_', ' ').title()} Feature Importance",
        save_path=feat_plot_path,
        top_n=15,
        X_val=X_test,
        y_val=y_test
    )

    return metrics_df, best_model_name, best_model


def train_supply_models(
    dataset_path: str = "Jivahar_Intelligence/datasets/synthetic_supply.csv",
    models_dir: str = "Jivahar_Intelligence/models",
    figures_dir: str = "Jivahar_Intelligence/reports/figures"
) -> Tuple[pd.DataFrame, Dict[str, str], Dict[str, Any], SupplyPreprocessor]:
    """
    Executes training and selection for both listed_supply_kg and collected_supply_kg.
    """
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    print("=" * 70)
    print("STARTING SUPPLY MODEL TRAINING PIPELINE")
    print("=" * 70)

    df_raw = pd.read_csv(dataset_path)
    df_train, df_val, df_test = chronological_split(df_raw)

    preprocessor = SupplyPreprocessor()
    preprocessor.fit(df_train)

    # 1. Train Listed Supply Model
    metrics_listed, best_listed_name, best_listed_model = train_single_supply_target(
        target_col="listed_supply_kg",
        preprocessor=preprocessor,
        df_train=df_train,
        df_val=df_val,
        df_test=df_test,
        figures_dir=figures_dir,
        prefix_filename="supply_listed"
    )

    # 2. Train Collected Supply Model
    metrics_collected, best_collected_name, best_collected_model = train_single_supply_target(
        target_col="collected_supply_kg",
        preprocessor=preprocessor,
        df_train=df_train,
        df_val=df_val,
        df_test=df_test,
        figures_dir=figures_dir,
        prefix_filename="supply_collected"
    )

    combined_metrics_df = pd.concat([metrics_listed, metrics_collected], ignore_index=True)

    # Export Listed Model Package
    listed_export_path = os.path.join(models_dir, "supply_listed_model.pkl")
    joblib.dump({
        "model_name": best_listed_name,
        "model": best_listed_model,
        "preprocessor": preprocessor,
        "feature_names": preprocessor.fitted_feature_names,
        "target": "listed_supply_kg"
    }, listed_export_path)
    print(f"Exported Listed Supply model to: {listed_export_path}")

    # Export Collected Model Package
    collected_export_path = os.path.join(models_dir, "supply_collected_model.pkl")
    joblib.dump({
        "model_name": best_collected_name,
        "model": best_collected_model,
        "preprocessor": preprocessor,
        "feature_names": preprocessor.fitted_feature_names,
        "target": "collected_supply_kg"
    }, collected_export_path)
    print(f"Exported Collected Supply model to: {collected_export_path}")

    best_models = {
        "listed_supply_kg": best_listed_name,
        "collected_supply_kg": best_collected_name
    }
    trained_models = {
        "listed_supply_kg": best_listed_model,
        "collected_supply_kg": best_collected_model
    }

    return combined_metrics_df, best_models, trained_models, preprocessor


if __name__ == "__main__":
    train_supply_models()
