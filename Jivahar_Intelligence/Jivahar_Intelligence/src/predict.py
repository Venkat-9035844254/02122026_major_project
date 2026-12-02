"""
Jivahar Intelligence - Standalone Forecasting Engine
====================================================
Provides reusable, framework-independent inference functions for food demand and
food supply prediction. Can be invoked directly from Python scripts, batch jobs,
or backend services without Flask or web server dependencies.
"""

import os
import sys
import tempfile

os.environ["LOKY_MAX_CPU_COUNT"] = "1"
os.environ["MPLCONFIGDIR"] = os.path.join(tempfile.gettempdir(), "matplotlib")

import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

# Ensure project root is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(PROJECT_ROOT)
for p in [WORKSPACE_ROOT, PROJECT_ROOT]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from Jivahar_Intelligence.src.preprocessing import DemandPreprocessor, SupplyPreprocessor
except ImportError:
    from src.preprocessing import DemandPreprocessor, SupplyPreprocessor

DEFAULT_MODELS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models"
)


class JivaharPredictor:
    """
    Inference orchestrator for Jivahar Intelligence.
    Loads exported joblib artifacts and exposes high-level prediction functions.
    """
    def __init__(self, models_dir: Optional[str] = None):
        self.models_dir = models_dir or DEFAULT_MODELS_DIR

        self.demand_package = None
        self.supply_listed_package = None
        self.supply_collected_package = None

        self._load_models()

    def _load_models(self):
        """Loads serialized model packages from the models directory."""
        demand_path = os.path.join(self.models_dir, "demand_model.pkl")
        listed_path = os.path.join(self.models_dir, "supply_listed_model.pkl")
        collected_path = os.path.join(self.models_dir, "supply_collected_model.pkl")

        if not os.path.exists(demand_path):
            raise FileNotFoundError(f"Demand model not found at: {demand_path}. Please run training first.")
        if not os.path.exists(listed_path):
            raise FileNotFoundError(f"Listed supply model not found at: {listed_path}. Please run training first.")
        if not os.path.exists(collected_path):
            raise FileNotFoundError(f"Collected supply model not found at: {collected_path}. Please run training first.")

        self.demand_package = joblib.load(demand_path)
        self.supply_listed_package = joblib.load(listed_path)
        self.supply_collected_package = joblib.load(collected_path)

    def predict_demand(
        self,
        area_id: str,
        date: str,
        features: Dict[str, Any]
    ) -> float:
        """
        Predicts expected food demand in kilograms for a specific locality and date.
        """
        row_dict = dict(features)
        row_dict["area_id"] = area_id
        row_dict["date"] = date

        # Auto-extract calendar features if missing
        dt = pd.to_datetime(date)
        if "day_of_week" not in row_dict:
            row_dict["day_of_week"] = dt.weekday()
        if "month" not in row_dict:
            row_dict["month"] = dt.month
        if "weekend_indicator" not in row_dict:
            row_dict["weekend_indicator"] = 1 if dt.weekday() in [5, 6] else 0
        if "festival_indicator" not in row_dict:
            row_dict["festival_indicator"] = 0

        df_input = pd.DataFrame([row_dict])
        preprocessor = self.demand_package["preprocessor"]
        model = self.demand_package["model"]

        X = preprocessor.transform(df_input)
        pred = float(model.predict(X)[0])
        return round(max(0.0, pred), 2)

    def predict_supply(
        self,
        area_id: str,
        date: str,
        features: Dict[str, Any]
    ) -> Dict[str, float]:
        """
        Predicts expected food supply in kilograms (both listed and collected).
        Strictly guarantees: collected_supply_kg <= listed_supply_kg.
        """
        row_dict = dict(features)
        row_dict["area_id"] = area_id
        row_dict["date"] = date

        dt = pd.to_datetime(date)
        if "day_of_week" not in row_dict:
            row_dict["day_of_week"] = dt.weekday()
        if "month" not in row_dict:
            row_dict["month"] = dt.month
        if "weekend_indicator" not in row_dict:
            row_dict["weekend_indicator"] = 1 if dt.weekday() in [5, 6] else 0
        if "festival_indicator" not in row_dict:
            row_dict["festival_indicator"] = 0
        if "seasonal_indicator" not in row_dict:
            # 1: Winter, 2: Summer, 3: Monsoon, 4: Autumn
            m = dt.month
            row_dict["seasonal_indicator"] = 1 if m in [12, 1, 2] else (2 if m in [3, 4, 5] else (3 if m in [6, 7, 8, 9] else 4))

        df_input = pd.DataFrame([row_dict])
        preprocessor = self.supply_listed_package["preprocessor"]

        X = preprocessor.transform(df_input)

        raw_listed = float(self.supply_listed_package["model"].predict(X)[0])
        raw_collected = float(self.supply_collected_package["model"].predict(X)[0])

        listed_pred = round(max(0.0, raw_listed), 2)
        collected_pred = round(max(0.0, raw_collected), 2)

        # Physical Invariant: Collected volume can never exceed listed volume
        if collected_pred > listed_pred:
            collected_pred = listed_pred

        return {
            "listed_supply_kg": listed_pred,
            "collected_supply_kg": collected_pred
        }

    def forecast_food_balance(
        self,
        area_id: str,
        date: str,
        demand_features: Dict[str, Any],
        supply_features: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Comprehensive locality forecast combining demand and supply to calculate
        surplus/shortage and actionable redistribution recommendations.
        """
        demand_kg = self.predict_demand(area_id, date, demand_features)
        supply_dict = self.predict_supply(area_id, date, supply_features)

        listed_supply_kg = supply_dict["listed_supply_kg"]
        collected_supply_kg = supply_dict["collected_supply_kg"]

        net_balance_kg = round(collected_supply_kg - demand_kg, 2)
        status = "SURPLUS" if net_balance_kg >= 0 else "DEFICIT"

        if status == "SURPLUS":
            recommendation = (
                f"Surplus of {net_balance_kg} kg available. Priority: dispatch surplus "
                f"food to neighboring deficit clusters or food banks."
            )
        else:
            deficit_abs = abs(net_balance_kg)
            recommendation = (
                f"Deficit of {deficit_abs} kg projected. Action: route surplus donations "
                f"from nearby supply clusters (e.g. APMC Market Yard or Gandhinagar)."
            )

        return {
            "locality_id": area_id,
            "date": date,
            "predicted_demand_kg": demand_kg,
            "predicted_listed_supply_kg": listed_supply_kg,
            "predicted_collected_supply_kg": collected_supply_kg,
            "net_balance_kg": net_balance_kg,
            "status": status,
            "recommendation": recommendation
        }


# Global singleton instance for easy import and usage
_PREDICTOR_INSTANCE: Optional[JivaharPredictor] = None

def get_predictor(models_dir: Optional[str] = None) -> JivaharPredictor:
    """Returns a cached JivaharPredictor instance."""
    global _PREDICTOR_INSTANCE
    if _PREDICTOR_INSTANCE is None:
        _PREDICTOR_INSTANCE = JivaharPredictor(models_dir)
    return _PREDICTOR_INSTANCE


def predict_demand(area_id: str, date: str, features: Dict[str, Any], models_dir: Optional[str] = None) -> float:
    """Top-level standalone demand prediction function."""
    predictor = get_predictor(models_dir)
    return predictor.predict_demand(area_id, date, features)


def predict_supply(area_id: str, date: str, features: Dict[str, Any], models_dir: Optional[str] = None) -> Dict[str, float]:
    """Top-level standalone supply prediction function."""
    predictor = get_predictor(models_dir)
    return predictor.predict_supply(area_id, date, features)


def forecast_food_balance(
    area_id: str,
    date: str,
    demand_features: Dict[str, Any],
    supply_features: Dict[str, Any],
    models_dir: Optional[str] = None
) -> Dict[str, Any]:
    """Top-level standalone food balance forecasting function."""
    predictor = get_predictor(models_dir)
    return predictor.forecast_food_balance(area_id, date, demand_features, supply_features)
