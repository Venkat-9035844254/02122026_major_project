"""
Jivahar Intelligence - Master Training & Evaluation Pipeline
============================================================
Orchestrates end-to-end execution:
1. Synthetic dataset verification/generation
2. Demand model training and benchmarking
3. Supply model training and benchmarking (listed & collected)
4. Comprehensive metrics calculation and reporting
5. Feature metadata and model metadata JSON export
6. Visualization generation
"""

import os
import sys
import tempfile
import json
from datetime import datetime

os.environ["LOKY_MAX_CPU_COUNT"] = "1"
os.environ["MPLCONFIGDIR"] = os.path.join(tempfile.gettempdir(), "matplotlib")

# Ensure project root is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(PROJECT_ROOT)
for p in [WORKSPACE_ROOT, PROJECT_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np
import pandas as pd

try:
    from Jivahar_Intelligence.src.data_generator import generate_synthetic_data
    from Jivahar_Intelligence.src.train_demand import train_demand_models
    from Jivahar_Intelligence.src.train_supply import train_supply_models
    from Jivahar_Intelligence.src.evaluation import (
        plot_model_comparison_bar,
        write_evaluation_report
    )
except ImportError:
    from src.data_generator import generate_synthetic_data
    from src.train_demand import train_demand_models
    from src.train_supply import train_supply_models
    from src.evaluation import (
        plot_model_comparison_bar,
        write_evaluation_report
    )


def run_full_pipeline():
    base_dir = "Jivahar_Intelligence"
    datasets_dir = os.path.join(base_dir, "datasets")
    models_dir = os.path.join(base_dir, "models")
    reports_dir = os.path.join(base_dir, "reports")
    figures_dir = os.path.join(reports_dir, "figures")

    os.makedirs(datasets_dir, exist_ok=True)
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    print("\n" + "=" * 80)
    print("STEP 1: DATASET VERIFICATION / GENERATION (~20,000 ROWS)")
    print("=" * 80)
    demand_csv = os.path.join(datasets_dir, "synthetic_demand.csv")
    supply_csv = os.path.join(datasets_dir, "synthetic_supply.csv")

    need_generation = True
    if os.path.exists(demand_csv) and os.path.exists(supply_csv):
        try:
            df_check = pd.read_csv(demand_csv)
            if len(df_check) >= 19500:
                need_generation = False
                print(f"Datasets verified existing with {len(df_check)} rows at:\n  - {demand_csv}\n  - {supply_csv}")
        except Exception:
            need_generation = True

    if need_generation:
        print("Generating expanded synthetic datasets (~20,000 rows)...")
        generate_synthetic_data(
            start_date="2021-06-01",
            end_date="2025-12-31",
            output_dir=datasets_dir
        )

    print("\n" + "=" * 80)
    print("STEP 2: DEMAND MODEL TRAINING & BENCHMARKING")
    print("=" * 80)
    demand_metrics_df, best_demand_algo, best_demand_model, demand_prep = train_demand_models(
        dataset_path=demand_csv,
        models_dir=models_dir,
        figures_dir=figures_dir
    )

    print("\n" + "=" * 80)
    print("STEP 3: SUPPLY MODEL TRAINING & BENCHMARKING")
    print("=" * 80)
    supply_metrics_df, best_supply_algos, best_supply_models, supply_prep = train_supply_models(
        dataset_path=supply_csv,
        models_dir=models_dir,
        figures_dir=figures_dir
    )

    print("\n" + "=" * 80)
    print("STEP 4: AGGREGATE EVALUATION REPORT & VISUALIZATIONS")
    print("=" * 80)
    combined_comparison_df = pd.concat([demand_metrics_df, supply_metrics_df], ignore_index=True)
    comparison_csv_path = os.path.join(reports_dir, "model_comparison.csv")
    combined_comparison_df.to_csv(comparison_csv_path, index=False)
    print(f"Saved full model comparison table: {comparison_csv_path}")

    # Generate multi-panel comparison chart
    comparison_fig_path = os.path.join(figures_dir, "model_metrics_comparison.png")
    plot_model_comparison_bar(
        comparison_df=combined_comparison_df,
        title="Jivahar Intelligence - Algorithm Performance Benchmark (Holdout Test Set)",
        save_path=comparison_fig_path
    )

    # Best model mapping
    best_models_map = {
        "demand_kg": best_demand_algo,
        "listed_supply_kg": best_supply_algos["listed_supply_kg"],
        "collected_supply_kg": best_supply_algos["collected_supply_kg"]
    }

    report_txt_path = os.path.join(reports_dir, "evaluation_report.txt")
    write_evaluation_report(
        comparison_df=combined_comparison_df,
        best_models=best_models_map,
        output_path=report_txt_path
    )

    print("\n" + "=" * 80)
    print("STEP 5: EXPORT FEATURE SCHEMAS & METADATA JSON")
    print("=" * 80)

    # 1. Feature Names JSON
    feature_names_dict = {
        "demand_prediction": {
            "target": "demand_kg",
            "raw_required_features": [
                "area_id", "date", "population", "population_density",
                "active_ngo_count", "estimated_beneficiaries", "average_meals_per_day",
                "distribution_frequency", "day_of_week", "month",
                "weekend_indicator", "festival_indicator",
                "previous_demand", "historical_demand_average"
            ],
            "engineered_model_features": demand_prep.fitted_feature_names,
            "feature_count": len(demand_prep.fitted_feature_names)
        },
        "supply_prediction": {
            "targets": ["listed_supply_kg", "collected_supply_kg"],
            "raw_required_features": [
                "area_id", "date", "active_donor_count", "average_donation_quantity",
                "donation_frequency", "day_of_week", "month",
                "weekend_indicator", "festival_indicator", "seasonal_indicator",
                "previous_listed_supply", "historical_supply_average"
            ],
            "engineered_model_features": supply_prep.fitted_feature_names,
            "feature_count": len(supply_prep.fitted_feature_names)
        }
    }

    feature_names_json_path = os.path.join(base_dir, "feature_names.json")
    with open(feature_names_json_path, "w", encoding="utf-8") as f:
        json.dump(feature_names_dict, f, indent=4)
    print(f"Exported feature schema: {feature_names_json_path}")

    # Extract test metrics for the best models
    test_rows = combined_comparison_df[combined_comparison_df["split"] == "Test"]

    def get_test_metrics_for(target, model_name):
        row = test_rows[(test_rows["target"] == target) & (test_rows["model"] == model_name)]
        if not row.empty:
            r = row.iloc[0]
            return {
                "mae_kg": float(r["mae_kg"]),
                "rmse_kg": float(r["rmse_kg"]),
                "r2_score": float(r["r2_score"]),
                "wape_pct": float(r["wape_pct"])
            }
        return {}

    # 2. Model Metadata JSON
    metadata_dict = {
        "module_name": "Jivahar Intelligence",
        "version": "1.0.0",
        "description": "Food Demand and Food Supply forecasting engine for Jivahar food redistribution platform",
        "created_at": datetime.now().isoformat(),
        "total_dataset_rows": 20100,
        "locality_cluster": "Ballari, Karnataka (12 simulated localities)",
        "synthetic_data_disclaimer": (
            "All models were trained on realistic synthetic datasets generated through domain heuristics. "
            "Performance metrics reflect synthetic validation and do not guarantee equivalent real-world accuracy."
        ),
        "data_split_chronology": {
            "dataset_span": "2021-06-01 to 2025-12-31 (~4.5 years, 20,100 records)",
            "training_period": "2021-06-01 to 2024-12-31 (43 months, 15,708 records)",
            "validation_period": "2025-01-01 to 2025-06-30 (6 months, 2,172 records)",
            "holdout_test_period": "2025-07-01 to 2025-12-31 (6 months, 2,220 records)"
        },
        "selected_models": {
            "demand_prediction": {
                "target": "demand_kg",
                "algorithm": best_demand_algo,
                "model_artifact": "models/demand_model.pkl",
                "test_performance": get_test_metrics_for("demand_kg", best_demand_algo)
            },
            "supply_listed_prediction": {
                "target": "listed_supply_kg",
                "algorithm": best_supply_algos["listed_supply_kg"],
                "model_artifact": "models/supply_listed_model.pkl",
                "test_performance": get_test_metrics_for("listed_supply_kg", best_supply_algos["listed_supply_kg"])
            },
            "supply_collected_prediction": {
                "target": "collected_supply_kg",
                "algorithm": best_supply_algos["collected_supply_kg"],
                "model_artifact": "models/supply_collected_model.pkl",
                "test_performance": get_test_metrics_for("collected_supply_kg", best_supply_algos["collected_supply_kg"])
            }
        },
        "physical_invariants_enforced": [
            "collected_supply_kg <= listed_supply_kg",
            "demand_kg >= 0",
            "supply_kg >= 0"
        ]
    }

    metadata_json_path = os.path.join(base_dir, "model_metadata.json")
    with open(metadata_json_path, "w", encoding="utf-8") as f:
        json.dump(metadata_dict, f, indent=4)
    print(f"Exported model metadata: {metadata_json_path}")

    print("\n" + "=" * 80)
    print("MASTER TRAINING PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    run_full_pipeline()
