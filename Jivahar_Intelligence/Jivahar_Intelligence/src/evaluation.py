"""
Jivahar Intelligence - Model Evaluation & Reporting
===================================================
Computes regression metrics (MAE, RMSE, R2, WAPE), generates visualization plots,
and exports comprehensive performance comparisons and text reports.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless execution
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List, Optional
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "", split_name: str = "") -> Dict[str, Any]:
    """
    Computes key performance metrics for regression forecasting:
    - MAE: Mean Absolute Error (kg)
    - RMSE: Root Mean Squared Error (kg)
    - R2: Coefficient of Determination
    - WAPE: Weighted Absolute Percentage Error (%) = sum(|y - y_hat|) / sum(y) * 100
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))

    sum_true = float(np.sum(y_true))
    if sum_true > 1e-6:
        wape = float((np.sum(np.abs(y_true - y_pred)) / sum_true) * 100.0)
    else:
        wape = 0.0

    return {
        "model": model_name,
        "split": split_name,
        "mae_kg": round(mae, 3),
        "rmse_kg": round(rmse, 3),
        "r2_score": round(r2, 4),
        "wape_pct": round(wape, 3)
    }


def plot_actual_vs_predicted(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    title: str,
    save_path: str,
    unit: str = "kg"
):
    """
    Generates a high-resolution 2-panel chart:
    1. Parity scatter plot (Actual vs Predicted) with 45-degree reference line.
    2. Residual / sequence tracking snapshot.
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    # Panel 1: Scatter
    axes[0].scatter(y_true, y_pred, alpha=0.35, color="#1f77b4", edgecolors="none", s=25)
    min_val = min(float(np.min(y_true)), float(np.min(y_pred)))
    max_val = max(float(np.max(y_true)), float(np.max(y_pred)))
    axes[0].plot([min_val, max_val], [min_val, max_val], color="#d62728", linestyle="--", lw=2, label="Ideal (y = x)")
    axes[0].set_xlabel(f"Actual ({unit})", fontsize=11, fontweight="bold")
    axes[0].set_ylabel(f"Predicted ({unit})", fontsize=11, fontweight="bold")
    axes[0].set_title(f"{title} - Parity Plot", fontsize=12, fontweight="bold")
    axes[0].grid(True, linestyle=":", alpha=0.6)
    axes[0].legend(loc="upper left")

    # Panel 2: Sample sequence tracking (first 100 consecutive test points)
    sample_len = min(100, len(y_true))
    sample_indices = np.arange(sample_len)
    axes[1].plot(sample_indices, y_true[:sample_len], color="#2ca02c", lw=2, label="Actual", alpha=0.85)
    axes[1].plot(sample_indices, y_pred[:sample_len], color="#ff7f0e", lw=1.8, linestyle="--", label="Predicted", alpha=0.95)
    axes[1].set_xlabel("Test Timeline / Observation Index (First 100 samples)", fontsize=11, fontweight="bold")
    axes[1].set_ylabel(f"Food Volume ({unit})", fontsize=11, fontweight="bold")
    axes[1].set_title(f"{title} - Sequence Tracking", fontsize=12, fontweight="bold")
    axes[1].grid(True, linestyle=":", alpha=0.6)
    axes[1].legend(loc="upper right")

    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Saved plot: {save_path}")


def plot_feature_importance(
    model: Any,
    feature_names: List[str],
    title: str,
    save_path: str,
    top_n: int = 15,
    X_val: Optional[np.ndarray] = None,
    y_val: Optional[np.ndarray] = None
):
    """
    Plots the top-N feature importances for tree-based models.
    Supports both native tree feature_importances_ and permutation importance.
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    if hasattr(model, "feature_importances_"):
        importances = model.feature_importances_
        method_label = "Gini / Impurity Importance"
    elif X_val is not None and y_val is not None:
        from sklearn.inspection import permutation_importance
        sample_size = min(300, len(X_val))
        perm = permutation_importance(
            model,
            X_val[:sample_size],
            y_val[:sample_size],
            n_repeats=5,
            random_state=42,
            n_jobs=1
        )
        importances = np.maximum(0.0, perm.importances_mean)
        method_label = "Permutation Importance (Holdout)"
    else:
        print(f"Model {type(model)} does not support feature_importances_ and no validation data passed. Skipping.")
        return

    feat_df = pd.DataFrame({
        "feature": feature_names,
        "importance": importances
    }).sort_values(by="importance", ascending=False).head(top_n)

    plt.figure(figsize=(10, 6), dpi=300)
    sns.barplot(data=feat_df, x="importance", y="feature", hue="feature", palette="Blues_r", legend=False)
    plt.title(f"{title} - Top {top_n} Features ({method_label})", fontsize=12, fontweight="bold")
    plt.xlabel("Relative Feature Importance Score", fontsize=11, fontweight="bold")
    plt.ylabel("Engineered Feature", fontsize=11, fontweight="bold")
    plt.grid(True, linestyle=":", alpha=0.6, axis="x")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Saved feature importance: {save_path}")


def plot_model_comparison_bar(
    comparison_df: pd.DataFrame,
    title: str,
    save_path: str
):
    """
    Plots multi-metric comparison across algorithms on the Test set.
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    test_rows = comparison_df[comparison_df["split"] == "Test"].copy()
    if test_rows.empty:
        test_rows = comparison_df.copy()

    fig, axes = plt.subplots(2, 2, figsize=(14, 10), dpi=300)

    metrics = [
        ("mae_kg", "MAE (kg - Lower is better)", "#1f77b4"),
        ("rmse_kg", "RMSE (kg - Lower is better)", "#d62728"),
        ("wape_pct", "WAPE (% - Lower is better)", "#ff7f0e"),
        ("r2_score", "R² Score (Higher is better)", "#2ca02c")
    ]

    for ax, (m_col, m_label, color) in zip(axes.flatten(), metrics):
        sns.barplot(
            data=test_rows,
            x="model",
            y=m_col,
            hue="target",
            ax=ax,
            palette="Set2"
        )
        ax.set_title(m_label, fontsize=11, fontweight="bold")
        ax.set_ylabel(m_col, fontsize=10)
        ax.set_xlabel("Algorithm", fontsize=10)
        ax.tick_params(axis="x", rotation=15)
        ax.grid(True, linestyle=":", alpha=0.5, axis="y")

    plt.suptitle(title, fontsize=14, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Saved metrics comparison chart: {save_path}")


def write_evaluation_report(
    comparison_df: pd.DataFrame,
    best_models: Dict[str, str],
    output_path: str = "Jivahar_Intelligence/reports/evaluation_report.txt"
):
    """
    Produces a detailed, professional evaluation report document.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("JIVAHAR INTELLIGENCE - MACHINE LEARNING MODEL EVALUATION REPORT\n")
        f.write("Food Redistribution Demand & Supply Forecasting Engine\n")
        f.write("Ballari Locality Cluster Simulation\n")
        f.write("=" * 80 + "\n\n")

        f.write("1. EXECUTIVE SUMMARY & MODEL SELECTION\n")
        f.write("-" * 80 + "\n")
        for target, best_algo in best_models.items():
            f.write(f"  * Best Performing Model for [{target}]: {best_algo}\n")
        f.write("\n")

        f.write("2. COMPLETE METRICS COMPARISON (Train, Validation, Test Splits)\n")
        f.write("-" * 80 + "\n")
        f.write(comparison_df.to_string(index=False))
        f.write("\n\n")

        f.write("3. SYNTHETIC DATA & PRODUCTION FORECASTING CAVEAT\n")
        f.write("-" * 80 + "\n")
        f.write(
            "IMPORTANT NOTICE:\n"
            "The performance metrics recorded herein (including high R² and low WAPE)\n"
            "reflect training and validation upon a carefully constructed synthetic dataset.\n"
            "Synthetic data was generated using theoretical urban hunger and food donation\n"
            "heuristics with controlled Gaussian noise and modeled seasonal/festival factors.\n"
            "WHILE THE STATISTICAL PATTERNS ARE DOMAIN-REALISTIC, THESE METRICS DO NOT\n"
            "REPRESENT PROVEN REAL-WORLD ACCURACY UNDER ACTUAL OPERATIONAL CONDITIONS.\n"
            "Prior to full-scale automated logistics dispatch, Jivahar must execute a\n"
            "cold-start observation period, collecting real-world donor listings, actual NGO\n"
            "beneficiary rollouts, and ground collection logs to fine-tune these models.\n\n"
        )

        f.write("4. MODEL ARCHITECTURE & POST-PROCESSING CONSTRAINTS\n")
        f.write("-" * 80 + "\n")
        f.write(
            "- Model 1 (Demand): Predicts required kg using beneficiary counts, meals per day,\n"
            "  NGO capacity, lag demand, historical rolling averages, and calendar flags.\n"
            "- Model 2 (Supply Listed): Predicts gross food volume offered by donors.\n"
            "- Model 3 (Supply Collected): Predicts net recoverable food volume.\n"
            "- Hard Physical Invariant: The inference pipeline enforces that\n"
            "  Collected Supply (kg) <= Listed Supply (kg) under all operational inputs.\n"
        )
        f.write("=" * 80 + "\n")

    print(f"Generated evaluation report: {output_path}")
