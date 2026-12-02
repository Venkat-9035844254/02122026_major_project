"""
Jivahar Intelligence - Data Preprocessing & Feature Engineering
===============================================================
Handles missing values, feature engineering, cyclic date encodings,
categorical transformations, and chronological data splitting without leakage.
"""

import numpy as np
import pandas as pd
from typing import Tuple, List, Dict, Any
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer


class DemandPreprocessor:
    """
    Preprocessing and feature engineering pipeline for Food Demand Prediction.
    Ensures strict separation between train and evaluation sets to prevent data leakage.
    """
    def __init__(self):
        self.raw_categorical_cols = ["area_id"]
        self.raw_numeric_cols = [
            "population", "population_density", "active_ngo_count",
            "estimated_beneficiaries", "average_meals_per_day",
            "distribution_frequency", "day_of_week", "month",
            "weekend_indicator", "festival_indicator",
            "previous_demand", "historical_demand_average"
        ]
        self.target_col = "demand_kg"

        self.num_imputer = SimpleImputer(strategy="median")
        self.cat_imputer = SimpleImputer(strategy="most_frequent")
        self.ohe = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
        self.scaler = StandardScaler()

        self.fitted_feature_names: List[str] = []
        self.is_fitted = False

    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Derives engineered interaction and cyclical date features."""
        df = df.copy()

        # Parse date if present for cyclical and calendar features
        if "date" in df.columns:
            dt = pd.to_datetime(df["date"])
            df["day_of_year"] = dt.dt.dayofyear
            df["quarter"] = dt.dt.quarter
        else:
            # Fallback if date is not passed
            df["day_of_year"] = df.get("day_of_week", 0) * 50 + 1
            df["quarter"] = ((df.get("month", 1) - 1) // 3) + 1

        # Cyclical transformations
        df["sin_day_of_week"] = np.sin(2 * np.pi * df["day_of_week"] / 7.0)
        df["cos_day_of_week"] = np.cos(2 * np.pi * df["day_of_week"] / 7.0)
        df["sin_month"] = np.sin(2 * np.pi * df["month"] / 12.0)
        df["cos_month"] = np.cos(2 * np.pi * df["month"] / 12.0)

        # Day of month cyclical features
        day_val = dt.dt.day if "date" in df.columns else 15
        df["sin_day_of_month"] = np.sin(2 * np.pi * day_val / 31.0)
        df["cos_day_of_month"] = np.cos(2 * np.pi * day_val / 31.0)

        # Domain interactions
        # 1. Total meal capacity load
        df["meals_load"] = df["estimated_beneficiaries"] * df["average_meals_per_day"]
        # 2. Beneficiary density per NGO
        df["beneficiaries_per_ngo"] = df["estimated_beneficiaries"] / (df["active_ngo_count"] + 1e-4)
        # 3. Ratio of yesterday's demand to 30-day moving average
        df["demand_to_hist_ratio"] = df["previous_demand"] / (df["historical_demand_average"] + 1e-4)
        # 4. Beneficiaries to population ratio
        df["beneficiary_vulnerability_rate"] = df["estimated_beneficiaries"] / (df["population"] + 1e-4)
        # 5. Demand momentum & relative deviation from baseline
        df["demand_momentum"] = df["previous_demand"] - df["historical_demand_average"]
        df["relative_demand_dev"] = df["demand_momentum"] / (df["historical_demand_average"] + 1e-4)
        # 6. High-impact event interaction (festival falling on weekend)
        df["fest_weekend"] = df["weekend_indicator"] * df["festival_indicator"]
        # 7. Weekly feeding capacity scale
        df["weekly_feeding_capacity"] = df["meals_load"] * (df["distribution_frequency"] / 7.0)

        return df

    def fit(self, df: pd.DataFrame):
        """Fits imputation, categorical encoding, and scaling on training data."""
        df_eng = self._engineer_features(df)

        # Impute numeric
        numeric_features = [
            c for c in df_eng.columns
            if c not in self.raw_categorical_cols + ["date", self.target_col]
        ]
        self.numeric_feature_names = numeric_features

        self.num_imputer.fit(df_eng[numeric_features])
        self.cat_imputer.fit(df_eng[self.raw_categorical_cols])

        # One hot encode locality
        cats_imputed = self.cat_imputer.transform(df_eng[self.raw_categorical_cols])
        self.ohe.fit(cats_imputed)
        ohe_col_names = list(self.ohe.get_feature_names_out(self.raw_categorical_cols))

        self.fitted_feature_names = numeric_features + ohe_col_names
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Transforms raw input dataframe into model-ready numpy array."""
        if not self.is_fitted:
            raise ValueError("DemandPreprocessor has not been fitted yet!")

        df_eng = self._engineer_features(df)

        # Ensure all expected numeric features exist
        for col in self.numeric_feature_names:
            if col not in df_eng.columns:
                df_eng[col] = np.nan

        num_data = self.num_imputer.transform(df_eng[self.numeric_feature_names])
        cat_data = self.cat_imputer.transform(df_eng[self.raw_categorical_cols])
        ohe_data = self.ohe.transform(cat_data)

        X = np.hstack([num_data, ohe_data])
        return X

    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        return self.fit(df).transform(df)


class SupplyPreprocessor:
    """
    Preprocessing and feature engineering pipeline for Food Supply Prediction
    (both Listed Supply and Collected Supply).
    """
    def __init__(self):
        self.raw_categorical_cols = ["area_id"]
        self.raw_numeric_cols = [
            "active_donor_count", "average_donation_quantity",
            "donation_frequency", "day_of_week", "month",
            "weekend_indicator", "festival_indicator", "seasonal_indicator",
            "previous_listed_supply", "historical_supply_average"
        ]
        self.target_cols = ["listed_supply_kg", "collected_supply_kg"]

        self.num_imputer = SimpleImputer(strategy="median")
        self.cat_imputer = SimpleImputer(strategy="most_frequent")
        self.ohe = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

        self.fitted_feature_names: List[str] = []
        self.is_fitted = False

    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Derives supply domain interactions and cyclical date features."""
        df = df.copy()

        # Parse date if present
        if "date" in df.columns:
            dt = pd.to_datetime(df["date"])
            df["day_of_year"] = dt.dt.dayofyear
            df["quarter"] = dt.dt.quarter
        else:
            df["day_of_year"] = df.get("day_of_week", 0) * 50 + 1
            df["quarter"] = ((df.get("month", 1) - 1) // 3) + 1

        # Cyclical transformations
        df["sin_day_of_week"] = np.sin(2 * np.pi * df["day_of_week"] / 7.0)
        df["cos_day_of_week"] = np.cos(2 * np.pi * df["day_of_week"] / 7.0)
        df["sin_month"] = np.sin(2 * np.pi * df["month"] / 12.0)
        df["cos_month"] = np.cos(2 * np.pi * df["month"] / 12.0)

        # Day of month cyclical features
        day_val = dt.dt.day if "date" in df.columns else 15
        df["sin_day_of_month"] = np.sin(2 * np.pi * day_val / 31.0)
        df["cos_day_of_month"] = np.cos(2 * np.pi * day_val / 31.0)

        # Domain interactions
        # 1. Total nominal donor potential volume
        df["potential_supply_volume"] = df["active_donor_count"] * df["average_donation_quantity"]
        # 2. Ratio of yesterday's listed supply to 30-day moving average
        df["supply_to_hist_ratio"] = df["previous_listed_supply"] / (df["historical_supply_average"] + 1e-4)
        # 3. Weekly donor frequency engagement weight
        df["weekly_donation_capacity"] = df["potential_supply_volume"] * (df["donation_frequency"] / 7.0)
        # 4. Supply momentum & relative deviation
        df["supply_momentum"] = df["previous_listed_supply"] - df["historical_supply_average"]
        df["relative_supply_dev"] = df["supply_momentum"] / (df["historical_supply_average"] + 1e-4)
        # 5. High-impact event interaction (festival falling on weekend)
        df["fest_weekend"] = df["weekend_indicator"] * df["festival_indicator"]
        # 6. Wedding season weekend surge (Nov, Dec, Apr, May weekends)
        is_wedding_season = df["month"].isin([4, 5, 11, 12]).astype(float)
        df["wedding_weekend_surge"] = df["weekend_indicator"] * is_wedding_season
        # 7. Monsoon logistics impact indicator
        df["monsoon_weather_impact"] = (df["seasonal_indicator"] == 3).astype(float)

        return df

    def fit(self, df: pd.DataFrame):
        df_eng = self._engineer_features(df)

        numeric_features = [
            c for c in df_eng.columns
            if c not in self.raw_categorical_cols + ["date"] + self.target_cols
        ]
        self.numeric_feature_names = numeric_features

        self.num_imputer.fit(df_eng[numeric_features])
        self.cat_imputer.fit(df_eng[self.raw_categorical_cols])

        cats_imputed = self.cat_imputer.transform(df_eng[self.raw_categorical_cols])
        self.ohe.fit(cats_imputed)
        ohe_col_names = list(self.ohe.get_feature_names_out(self.raw_categorical_cols))

        self.fitted_feature_names = numeric_features + ohe_col_names
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("SupplyPreprocessor has not been fitted yet!")

        df_eng = self._engineer_features(df)

        for col in self.numeric_feature_names:
            if col not in df_eng.columns:
                df_eng[col] = np.nan

        num_data = self.num_imputer.transform(df_eng[self.numeric_feature_names])
        cat_data = self.cat_imputer.transform(df_eng[self.raw_categorical_cols])
        ohe_data = self.ohe.transform(cat_data)

        X = np.hstack([num_data, ohe_data])
        return X

    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        return self.fit(df).transform(df)


def chronological_split(
    df: pd.DataFrame,
    train_end_date: str = "2024-12-31",
    val_end_date: str = "2025-06-30"
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Performs chronological splitting of the dataset:
    - Train: observations <= train_end_date (2021-06-01 to 2024-12-31, ~15,708 rows)
    - Validation: train_end_date < observations <= val_end_date (2025-01-01 to 2025-06-30, ~2,172 rows)
    - Test: observations > val_end_date (2025-07-01 to 2025-12-31, ~2,220 rows)
    """
    df_sorted = df.sort_values(by=["date", "area_id"]).reset_index(drop=True)

    df_train = df_sorted[df_sorted["date"] <= train_end_date].copy()
    df_val = df_sorted[(df_sorted["date"] > train_end_date) & (df_sorted["date"] <= val_end_date)].copy()
    df_test = df_sorted[df_sorted["date"] > val_end_date].copy()

    print(f"Chronological split summary:")
    print(f"  Train set:      {df_train['date'].min()} to {df_train['date'].max()} ({len(df_train)} rows)")
    print(f"  Validation set: {df_val['date'].min()} to {df_val['date'].max()} ({len(df_val)} rows)")
    print(f"  Test set:       {df_test['date'].min()} to {df_test['date'].max()} ({len(df_test)} rows)")

    return df_train, df_val, df_test
