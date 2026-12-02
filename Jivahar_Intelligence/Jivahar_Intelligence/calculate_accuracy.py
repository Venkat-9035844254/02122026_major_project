"""
Jivahar Intelligence - Model Accuracy & Performance Calculator
==============================================================
Evaluates the trained Jivahar models against test, validation, or full datasets.
Computes comprehensive accuracy metrics:
1. Forecasting Accuracy (% = 100 - WAPE)
2. Tolerance Band Accuracy (% of predictions within +/-5%, +/-10%, +/-15% of actual)
3. R2 Score (% Variance Explained)
4. MAE (Mean Absolute Error in kg)
5. RMSE (Root Mean Squared Error in kg)
6. Locality-by-Locality Accuracy Breakdown (across all 12 Ballari localities)

Usage:
    python calculate_accuracy.py
    python calculate_accuracy.py --split test
    python calculate_accuracy.py --split validation
    python calculate_accuracy.py --split all
"""

import os
import sys
import argparse
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple

# Ensure project root is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from src.preprocessing import chronological_split


def compute_accuracy_suite(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Computes an extensive accuracy and error suite for regression forecasting.
    """
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)

    # 1. Basic Errors
    mae = float(np.mean(np.abs(y_true - y_pred)))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    medae = float(np.median(np.abs(y_true - y_pred)))

    # 2. R2 Score
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    ss_res = np.sum((y_true - y_pred) ** 2)
    r2 = 1.0 - (ss_res / (ss_tot + 1e-8))

    # 3. WAPE (Weighted Absolute Percentage Error) & WAPE-based Accuracy
    sum_true = np.sum(y_true)
    if sum_true > 1e-6:
        wape_pct = (np.sum(np.abs(y_true - y_pred)) / sum_true) * 100.0
    else:
        wape_pct = 0.0
    wape_accuracy = max(0.0, 100.0 - wape_pct)

    # 4. Tolerance Band Accuracy (predictions within +/- X% of actual ground truth)
    abs_pct_error = np.abs((y_true - y_pred) / (y_true + 1e-5)) * 100.0
    acc_within_5pct = float(np.mean(abs_pct_error <= 5.0) * 100.0)
    acc_within_10pct = float(np.mean(abs_pct_error <= 10.0) * 100.0)
    acc_within_15pct = float(np.mean(abs_pct_error <= 15.0) * 100.0)
    mape = float(np.mean(abs_pct_error))

    return {
        "wape_accuracy_pct": round(wape_accuracy, 2),
        "wape_pct": round(wape_pct, 2),
        "r2_score": round(r2, 4),
        "mae_kg": round(mae, 2),
        "rmse_kg": round(rmse, 2),
        "medae_kg": round(medae, 2),
        "mape_pct": round(mape, 2),
        "within_5pct_accuracy": round(acc_within_5pct, 2),
        "within_10pct_accuracy": round(acc_within_10pct, 2),
        "within_15pct_accuracy": round(acc_within_15pct, 2),
        "sample_count": len(y_true)
    }


def evaluate_model_on_data(package_path: str, df_subset: pd.DataFrame, target_col: str) -> Tuple[Dict[str, float], pd.DataFrame]:
    """Loads a serialized model package and computes global & per-locality accuracy."""
    if not os.path.exists(package_path):
        raise FileNotFoundError(f"Model file not found: {package_path}. Please train the model first.")

    pkg = joblib.load(package_path)
    model = pkg["model"]
    prep = pkg["preprocessor"]

    X = prep.transform(df_subset)
    y_true = df_subset[target_col].values
    y_pred = model.predict(X)

    # Post-process clipping at 0
    y_pred = np.maximum(0.0, y_pred)

    # Overall accuracy
    overall_acc = compute_accuracy_suite(y_true, y_pred)

    # Locality breakdown
    locality_records = []
    df_eval = df_subset.copy()
    df_eval["pred"] = y_pred

    for area_id, group in df_eval.groupby("area_id"):
        sub_true = group[target_col].values
        sub_pred = group["pred"].values
        sub_metrics = compute_accuracy_suite(sub_true, sub_pred)
        locality_records.append({
            "locality": area_id,
            "samples": len(group),
            "mae_kg": sub_metrics["mae_kg"],
            "wape_pct": sub_metrics["wape_pct"],
            "accuracy_pct": sub_metrics["wape_accuracy_pct"],
            "within_10pct": sub_metrics["within_10pct_accuracy"],
            "r2_score": sub_metrics["r2_score"]
        })

    locality_df = pd.DataFrame(locality_records).sort_values(by="accuracy_pct", ascending=False)
    return overall_acc, locality_df


def print_banner(text: str):
    print("\n" + "=" * 80)
    print(f" {text.center(78)} ")
    print("=" * 80)


def print_scorecard(target_title: str, metrics: Dict[str, Any]):
    print(f"\nTarget: [{target_title}]  |  Samples: {metrics['sample_count']}")
    print("-" * 80)
    print(f"  * Forecasting Accuracy (100 - WAPE):    {metrics['wape_accuracy_pct']}%")
    print(f"  * Weighted Abs Percentage Error (WAPE):  {metrics['wape_pct']}%")
    print(f"  * Coefficient of Determination (R2):     {metrics['r2_score']} ({round(metrics['r2_score']*100, 2)}% variance explained)")
    print(f"  * Mean Absolute Error (MAE):             {metrics['mae_kg']} kg")
    print(f"  * Root Mean Squared Error (RMSE):        {metrics['rmse_kg']} kg")
    print(f"  * Median Absolute Error:                 {metrics['medae_kg']} kg")
    print(f"  * Predictions within +/- 5% of actual:   {metrics['within_5pct_accuracy']}%")
    print(f"  * Predictions within +/- 10% of actual:  {metrics['within_10pct_accuracy']}%")
    print(f"  * Predictions within +/- 15% of actual:  {metrics['within_15pct_accuracy']}%")


def main():
    parser = argparse.ArgumentParser(description="Calculate Accuracy for Jivahar Intelligence Models")
    parser.add_argument(
        "--split",
        type=str,
        default="test",
        choices=["test", "validation", "train", "all"],
        help="Dataset split to evaluate (default: test)"
    )
    args = parser.parse_args()

    demand_csv = os.path.join(CURRENT_DIR, "datasets", "synthetic_demand.csv")
    supply_csv = os.path.join(CURRENT_DIR, "datasets", "synthetic_supply.csv")

    demand_pkg_path = os.path.join(CURRENT_DIR, "models", "demand_model.pkl")
    listed_pkg_path = os.path.join(CURRENT_DIR, "models", "supply_listed_model.pkl")
    collected_pkg_path = os.path.join(CURRENT_DIR, "models", "supply_collected_model.pkl")

    if not os.path.exists(demand_csv) or not os.path.exists(supply_csv):
        print(f"Error: Datasets missing at {CURRENT_DIR}/datasets. Please generate data first.")
        sys.exit(1)

    df_demand = pd.read_csv(demand_csv)
    df_supply = pd.read_csv(supply_csv)

    d_train, d_val, d_test = chronological_split(df_demand)
    s_train, s_val, s_test = chronological_split(df_supply)

    # Determine subset
    split_name = args.split.upper()
    if args.split == "test":
        eval_demand = d_test
        eval_supply = s_test
    elif args.split == "validation":
        eval_demand = d_val
        eval_supply = s_val
    elif args.split == "train":
        eval_demand = d_train
        eval_supply = s_train
    else:  # all
        eval_demand = df_demand
        eval_supply = df_supply
        split_name = "FULL DATASET (20,100 ROWS)"

    print_banner(f"JIVAHAR INTELLIGENCE - ACCURACY & PERFORMANCE AUDIT [{split_name}]")
    print(f"Dataset Evaluation Range: {eval_demand['date'].min()} to {eval_demand['date'].max()}")
    print(f"Total Observations Evaluated: {len(eval_demand)} records across 12 localities")

    # 1. Food Demand Accuracy
    demand_acc, demand_loc_df = evaluate_model_on_data(demand_pkg_path, eval_demand, "demand_kg")
    print_scorecard("FOOD DEMAND PREDICTION (demand_kg)", demand_acc)

    print("\n  Locality Accuracy Breakdown (Demand):")
    print("  " + "-" * 76)
    print(f"  {'Locality ID':<26} {'Samples':<8} {'MAE (kg)':<10} {'WAPE (%)':<10} {'Accuracy':<10} {'Within 10%'}")
    print("  " + "-" * 76)
    for _, row in demand_loc_df.iterrows():
        print(f"  {row['locality']:<26} {int(row['samples']):<8} {row['mae_kg']:<10.2f} {row['wape_pct']:>6.2f}%    {row['accuracy_pct']:>6.2f}%    {row['within_10pct']:>6.1f}%")

    # 2. Listed Supply Accuracy
    listed_acc, listed_loc_df = evaluate_model_on_data(listed_pkg_path, eval_supply, "listed_supply_kg")
    print_scorecard("LISTED FOOD SUPPLY (listed_supply_kg)", listed_acc)

    # 3. Collected Supply Accuracy
    collected_acc, collected_loc_df = evaluate_model_on_data(collected_pkg_path, eval_supply, "collected_supply_kg")
    print_scorecard("COLLECTED FOOD SUPPLY (collected_supply_kg)", collected_acc)

    print("\n  Locality Accuracy Breakdown (Collected Supply):")
    print("  " + "-" * 76)
    print(f"  {'Locality ID':<26} {'Samples':<8} {'MAE (kg)':<10} {'WAPE (%)':<10} {'Accuracy':<10} {'Within 10%'}")
    print("  " + "-" * 76)
    for _, row in collected_loc_df.iterrows():
        print(f"  {row['locality']:<26} {int(row['samples']):<8} {row['mae_kg']:<10.2f} {row['wape_pct']:>6.2f}%    {row['accuracy_pct']:>6.2f}%    {row['within_10pct']:>6.1f}%")

    # Overall Summary
    print_banner("EXECUTIVE ACCURACY SUMMARY")
    print(f"  * Model 1 [Food Demand]:      {demand_acc['wape_accuracy_pct']}% Accuracy  |  MAE: {demand_acc['mae_kg']} kg  |  R2: {demand_acc['r2_score']}")
    print(f"  * Model 2 [Listed Supply]:    {listed_acc['wape_accuracy_pct']}% Accuracy  |  MAE: {listed_acc['mae_kg']} kg  |  R2: {listed_acc['r2_score']}")
    print(f"  * Model 3 [Collected Supply]: {collected_acc['wape_accuracy_pct']}% Accuracy  |  MAE: {collected_acc['mae_kg']} kg  |  R2: {collected_acc['r2_score']}")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
