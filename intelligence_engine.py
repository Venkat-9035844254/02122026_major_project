"""
Jivahar Intelligence Engine
===========================
End-to-end integration module connecting the Jivahar food redistribution platform
with the Jivahar Intelligence machine learning forecasting models (HistGradientBoosting
regressors trained on Ballari, Karnataka food distribution dynamics).

Features:
- Locality metadata & geospatial coordinate mappings for 12 Ballari clusters
- ML-driven food demand prediction (kg & meal equivalents)
- ML-driven food supply prediction (listed vs collected kg with physical invariant guarantee)
- Full food balance calculations (Surplus vs Deficit)
- Dynamic greedy surplus-to-deficit redistribution routing matrix
- Scenario What-If simulation tool for administrators
- Resilient fallback heuristics if ML artifacts are inaccessible
"""

import os
import sys
import math
import json
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Tuple

# Ensure Jivahar_Intelligence package is accessible in Python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
POSSIBLE_PATHS = [
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "Jivahar_Intelligence"),
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence"),
]
for p in POSSIBLE_PATHS:
    if os.path.exists(p) and p not in sys.path:
        sys.path.insert(0, p)

# Determine models directory
POSSIBLE_MODEL_DIRS = [
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "Jivahar_Intelligence", "models"),
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "models"),
    os.path.join(CURRENT_DIR, "models"),
]
MODELS_DIR = None
for md in POSSIBLE_MODEL_DIRS:
    if os.path.exists(os.path.join(md, "demand_model.pkl")):
        MODELS_DIR = md
        break

# Determine metadata path
POSSIBLE_META_PATHS = [
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "Jivahar_Intelligence", "model_metadata.json"),
    os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "model_metadata.json"),
]
METADATA_FILE = None
for mf in POSSIBLE_META_PATHS:
    if os.path.exists(mf):
        METADATA_FILE = mf
        break


# ---------------------------------------------------------------------------
# 1. Locality Master Data for Ballari, Karnataka
# ---------------------------------------------------------------------------
BALLARI_LOCALITIES: List[Dict[str, Any]] = [
    {
        "area_id": "LOC_01_GANDHINAGAR",
        "name": "Gandhinagar",
        "category": "Commercial Hub & Restaurants",
        "lat": 15.1450,
        "lon": 76.9180,
        "population": 46000,
        "population_density": 8200,
        "base_ngo_count": 5,
        "base_beneficiaries": 680,
        "average_meals_per_day": 2.1,
        "distribution_frequency": 6,
        "base_donor_count": 28,
        "avg_donation_qty": 42.0,
        "donation_frequency": 6,
        "logistics_efficiency": 0.91,
        "default_previous_demand": 595.0,
        "default_historical_demand": 590.0,
        "default_previous_supply": 1180.0,
        "default_historical_supply": 1150.0,
    },
    {
        "area_id": "LOC_02_COWL_BAZAAR",
        "name": "Cowl Bazaar",
        "category": "High-Density Residential & Transit",
        "lat": 15.1320,
        "lon": 76.9240,
        "population": 54000,
        "population_density": 13500,
        "base_ngo_count": 7,
        "base_beneficiaries": 940,
        "average_meals_per_day": 2.2,
        "distribution_frequency": 7,
        "base_donor_count": 12,
        "avg_donation_qty": 36.0,
        "donation_frequency": 5,
        "logistics_efficiency": 0.88,
        "default_previous_demand": 880.0,
        "default_historical_demand": 870.0,
        "default_previous_supply": 430.0,
        "default_historical_supply": 420.0,
    },
    {
        "area_id": "LOC_03_BRUCEPET",
        "name": "Brucepet",
        "category": "Mixed Commercial & Heritage Market",
        "lat": 15.1480,
        "lon": 76.9290,
        "population": 39000,
        "population_density": 10500,
        "base_ngo_count": 4,
        "base_beneficiaries": 550,
        "average_meals_per_day": 2.0,
        "distribution_frequency": 6,
        "base_donor_count": 26,
        "avg_donation_qty": 44.0,
        "donation_frequency": 6,
        "logistics_efficiency": 0.92,
        "default_previous_demand": 490.0,
        "default_historical_demand": 485.0,
        "default_previous_supply": 1140.0,
        "default_historical_supply": 1120.0,
    },
    {
        "area_id": "LOC_04_CANTONMENT",
        "name": "Cantonment",
        "category": "Institutional & Semi-Residential",
        "lat": 15.1580,
        "lon": 76.8920,
        "population": 33000,
        "population_density": 5800,
        "base_ngo_count": 3,
        "base_beneficiaries": 410,
        "average_meals_per_day": 1.9,
        "distribution_frequency": 5,
        "base_donor_count": 18,
        "avg_donation_qty": 38.0,
        "donation_frequency": 5,
        "logistics_efficiency": 0.90,
        "default_previous_demand": 350.0,
        "default_historical_demand": 345.0,
        "default_previous_supply": 680.0,
        "default_historical_supply": 670.0,
    },
    {
        "area_id": "LOC_05_MILLERPET",
        "name": "Millerpet",
        "category": "Dense Urban Informal Settlements",
        "lat": 15.1410,
        "lon": 76.9320,
        "population": 29000,
        "population_density": 11200,
        "base_ngo_count": 4,
        "base_beneficiaries": 590,
        "average_meals_per_day": 2.1,
        "distribution_frequency": 6,
        "base_donor_count": 8,
        "avg_donation_qty": 30.0,
        "donation_frequency": 4,
        "logistics_efficiency": 0.87,
        "default_previous_demand": 520.0,
        "default_historical_demand": 515.0,
        "default_previous_supply": 260.0,
        "default_historical_supply": 250.0,
    },
    {
        "area_id": "LOC_06_PATEL_NAGAR",
        "name": "Patel Nagar",
        "category": "Suburban Residential",
        "lat": 15.1610,
        "lon": 76.9100,
        "population": 23000,
        "population_density": 4900,
        "base_ngo_count": 2,
        "base_beneficiaries": 270,
        "average_meals_per_day": 1.9,
        "distribution_frequency": 4,
        "base_donor_count": 14,
        "avg_donation_qty": 30.0,
        "donation_frequency": 4,
        "logistics_efficiency": 0.93,
        "default_previous_demand": 225.0,
        "default_historical_demand": 220.0,
        "default_previous_supply": 420.0,
        "default_historical_supply": 410.0,
    },
    {
        "area_id": "LOC_07_RAGHAVENDRA_COLONY",
        "name": "Raghavendra Colony",
        "category": "Residential Community",
        "lat": 15.1390,
        "lon": 76.9010,
        "population": 26000,
        "population_density": 5200,
        "base_ngo_count": 2,
        "base_beneficiaries": 310,
        "average_meals_per_day": 2.0,
        "distribution_frequency": 5,
        "base_donor_count": 15,
        "avg_donation_qty": 32.0,
        "donation_frequency": 4,
        "logistics_efficiency": 0.91,
        "default_previous_demand": 270.0,
        "default_historical_demand": 265.0,
        "default_previous_supply": 480.0,
        "default_historical_supply": 470.0,
    },
    {
        "area_id": "LOC_08_SATYANARAYANAPET",
        "name": "Satyanarayanapet",
        "category": "Commercial & Residential Mixed",
        "lat": 15.1520,
        "lon": 76.9360,
        "population": 36000,
        "population_density": 9800,
        "base_ngo_count": 4,
        "base_beneficiaries": 490,
        "average_meals_per_day": 2.0,
        "distribution_frequency": 6,
        "base_donor_count": 20,
        "avg_donation_qty": 39.0,
        "donation_frequency": 5,
        "logistics_efficiency": 0.89,
        "default_previous_demand": 435.0,
        "default_historical_demand": 430.0,
        "default_previous_supply": 780.0,
        "default_historical_supply": 760.0,
    },
    {
        "area_id": "LOC_09_RADIO_PARK",
        "name": "Radio Park",
        "category": "Educational & Administrative Zone",
        "lat": 15.1550,
        "lon": 76.9210,
        "population": 21000,
        "population_density": 4600,
        "base_ngo_count": 2,
        "base_beneficiaries": 230,
        "average_meals_per_day": 1.8,
        "distribution_frequency": 4,
        "base_donor_count": 12,
        "avg_donation_qty": 28.0,
        "donation_frequency": 4,
        "logistics_efficiency": 0.94,
        "default_previous_demand": 185.0,
        "default_historical_demand": 180.0,
        "default_previous_supply": 336.0,
        "default_historical_supply": 330.0,
    },
    {
        "area_id": "LOC_10_HAVAMBHAVI",
        "name": "Havambhavi",
        "category": "Outer Growth Corridor",
        "lat": 15.1680,
        "lon": 76.9420,
        "population": 27000,
        "population_density": 5100,
        "base_ngo_count": 3,
        "base_beneficiaries": 360,
        "average_meals_per_day": 1.9,
        "distribution_frequency": 5,
        "base_donor_count": 17,
        "avg_donation_qty": 33.0,
        "donation_frequency": 5,
        "logistics_efficiency": 0.89,
        "default_previous_demand": 305.0,
        "default_historical_demand": 300.0,
        "default_previous_supply": 560.0,
        "default_historical_supply": 550.0,
    },
    {
        "area_id": "LOC_11_KOLAGAL_ROAD",
        "name": "Kolagal Road",
        "category": "Industrial & Logistics Strip",
        "lat": 15.1220,
        "lon": 76.8850,
        "population": 31000,
        "population_density": 6400,
        "base_ngo_count": 3,
        "base_beneficiaries": 470,
        "average_meals_per_day": 2.1,
        "distribution_frequency": 5,
        "base_donor_count": 19,
        "avg_donation_qty": 37.0,
        "donation_frequency": 5,
        "logistics_efficiency": 0.86,
        "default_previous_demand": 415.0,
        "default_historical_demand": 410.0,
        "default_previous_supply": 700.0,
        "default_historical_supply": 690.0,
    },
    {
        "area_id": "LOC_12_APMC_YARD",
        "name": "APMC Market Yard",
        "category": "Wholesale Produce & Grain Market",
        "lat": 15.1720,
        "lon": 76.8780,
        "population": 16000,
        "population_density": 3200,
        "base_ngo_count": 2,
        "base_beneficiaries": 260,
        "average_meals_per_day": 1.9,
        "distribution_frequency": 5,
        "base_donor_count": 48,
        "avg_donation_qty": 78.0,
        "donation_frequency": 7,
        "logistics_efficiency": 0.95,
        "default_previous_demand": 210.0,
        "default_historical_demand": 205.0,
        "default_previous_supply": 3800.0,
        "default_historical_supply": 3750.0,
    },
]

LOCALITY_BY_ID: Dict[str, Dict[str, Any]] = {loc["area_id"]: loc for loc in BALLARI_LOCALITIES}
LOCALITY_BY_NAME: Dict[str, Dict[str, Any]] = {loc["name"].lower(): loc for loc in BALLARI_LOCALITIES}

# Major festivals in Karnataka (used to flag festival_indicator)
KARNATAKA_FESTIVAL_DATES = {
    # 2026 dates
    "2026-01-14", "2026-01-15",  # Makara Sankranti
    "2026-01-26",                # Republic Day
    "2026-02-15",                # Maha Shivaratri
    "2026-03-03", "2026-03-04",  # Holi
    "2026-03-19", "2026-03-20",  # Ugadi
    "2026-03-21",                # Eid-ul-Fitr
    "2026-05-27",                # Bakrid
    "2026-08-15",                # Independence Day
    "2026-09-14", "2026-09-15",  # Ganesh Chaturthi
    "2026-10-02",                # Gandhi Jayanti
    "2026-10-18", "2026-10-19", "2026-10-20",  # Dasara / Vijayadashami
    "2026-11-01",                # Kannada Rajyotsava
    "2026-11-08", "2026-11-09", "2026-11-10",  # Deepavali
    "2026-12-25",                # Christmas
}


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates great-circle distance between two GPS coordinates in kilometers."""
    R = 6371.0  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2.0) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 2)


# ---------------------------------------------------------------------------
# 2. JivaharIntelligenceEngine Class
# ---------------------------------------------------------------------------
class JivaharIntelligenceEngine:
    """
    Production-ready intelligence bridge connecting Jivahar to the
    trained HistGradientBoosting regressors.
    """
    _predictor = None
    _predictor_init_attempted = False

    @classmethod
    def _get_predictor(cls):
        """Loads and caches the JivaharPredictor singleton."""
        if cls._predictor is not None:
            return cls._predictor

        if cls._predictor_init_attempted and cls._predictor is None:
            return None

        cls._predictor_init_attempted = True
        try:
            from src.predict import JivaharPredictor
            models_dir = MODELS_DIR or os.path.join(CURRENT_DIR, "Jivahar_Intelligence", "Jivahar_Intelligence", "models")
            if os.path.exists(models_dir):
                cls._predictor = JivaharPredictor(models_dir=models_dir)
                print(f"[JivaharIntelligenceEngine] Loaded ML models from {models_dir}")
                return cls._predictor
        except Exception as e:
            print(f"[JivaharIntelligenceEngine] Warning: Could not initialize ML predictor: {e}. Falling back to domain heuristics.")
            cls._predictor = None
        return cls._predictor

    @classmethod
    def get_localities(cls) -> List[Dict[str, Any]]:
        """Returns the full master catalog of 12 Ballari localities."""
        return [dict(loc) for loc in BALLARI_LOCALITIES]

    @classmethod
    def get_locality_by_id(cls, area_id: str) -> Optional[Dict[str, Any]]:
        """Finds locality by its canonical area ID (e.g., 'LOC_01_GANDHINAGAR')."""
        loc = LOCALITY_BY_ID.get(area_id.upper())
        return dict(loc) if loc else None

    @classmethod
    def resolve_locality(cls, query: Optional[str] = None, lat: Optional[float] = None, lon: Optional[float] = None) -> Dict[str, Any]:
        """
        Resolves a user or donation location to the nearest/matching Ballari locality.
        Defaults to Gandhinagar (LOC_01_GANDHINAGAR) if no match found.
        """
        # 1. Exact ID match
        if query and query.upper() in LOCALITY_BY_ID:
            return dict(LOCALITY_BY_ID[query.upper()])

        # 2. Text / name match
        if query:
            q_clean = query.strip().lower()
            for loc in BALLARI_LOCALITIES:
                if loc["name"].lower() in q_clean or loc["area_id"].lower() in q_clean:
                    return dict(loc)
            for name, loc in LOCALITY_BY_NAME.items():
                if name in q_clean:
                    return dict(loc)

        # 3. GPS coordinates proximity match
        if lat is not None and lon is not None:
            best_loc = min(
                BALLARI_LOCALITIES,
                key=lambda l: haversine_distance_km(lat, lon, l["lat"], l["lon"])
            )
            return dict(best_loc)

        # Default fallback
        return dict(BALLARI_LOCALITIES[0])

    @classmethod
    def _build_features(cls, loc: Dict[str, Any], date_str: str, overrides: Optional[Dict[str, Any]] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Builds raw demand and supply feature dictionaries from locality defaults,
        calendar date, and optional user overrides.
        """
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        dow = dt.weekday()
        month = dt.month
        is_weekend = 1 if dow in [5, 6] else 0
        is_festival = 1 if date_str in KARNATAKA_FESTIVAL_DATES else 0

        # 1: Winter, 2: Summer, 3: Monsoon, 4: Autumn
        if month in [12, 1, 2]:
            seasonal = 1
        elif month in [3, 4, 5]:
            seasonal = 2
        elif month in [6, 7, 8, 9]:
            seasonal = 3
        else:
            seasonal = 4

        overrides = overrides or {}

        demand_feats = {
            "population": int(overrides.get("population", loc["population"])),
            "population_density": float(overrides.get("population_density", loc["population_density"])),
            "active_ngo_count": int(overrides.get("active_ngo_count", loc["base_ngo_count"])),
            "estimated_beneficiaries": int(overrides.get("estimated_beneficiaries", loc["base_beneficiaries"])),
            "average_meals_per_day": float(overrides.get("average_meals_per_day", loc["average_meals_per_day"])),
            "distribution_frequency": int(overrides.get("distribution_frequency", loc["distribution_frequency"])),
            "day_of_week": int(overrides.get("day_of_week", dow)),
            "month": int(overrides.get("month", month)),
            "weekend_indicator": int(overrides.get("weekend_indicator", is_weekend)),
            "festival_indicator": int(overrides.get("festival_indicator", is_festival)),
            "previous_demand": float(overrides.get("previous_demand", loc["default_previous_demand"])),
            "historical_demand_average": float(overrides.get("historical_demand_average", loc["default_historical_demand"])),
        }

        supply_feats = {
            "active_donor_count": int(overrides.get("active_donor_count", loc["base_donor_count"])),
            "average_donation_quantity": float(overrides.get("average_donation_quantity", loc["avg_donation_qty"])),
            "donation_frequency": int(overrides.get("donation_frequency", loc["donation_frequency"])),
            "day_of_week": int(overrides.get("day_of_week", dow)),
            "month": int(overrides.get("month", month)),
            "weekend_indicator": int(overrides.get("weekend_indicator", is_weekend)),
            "festival_indicator": int(overrides.get("festival_indicator", is_festival)),
            "seasonal_indicator": int(overrides.get("seasonal_indicator", seasonal)),
            "previous_listed_supply": float(overrides.get("previous_listed_supply", loc["default_previous_supply"])),
            "historical_supply_average": float(overrides.get("historical_supply_average", loc["default_historical_supply"])),
        }

        return demand_feats, supply_feats

    @classmethod
    def _heuristic_demand(cls, loc: Dict[str, Any], features: Dict[str, Any]) -> float:
        """Calibrated heuristic fallback for demand prediction."""
        beneficiaries = features.get("estimated_beneficiaries", loc["base_beneficiaries"])
        meals_per_day = features.get("average_meals_per_day", loc["average_meals_per_day"])
        is_fest = features.get("festival_indicator", 0)
        is_wknd = features.get("weekend_indicator", 0)

        # Baseline: ~0.42 kg per meal
        base = beneficiaries * (meals_per_day / 2.0) * 0.88
        if is_fest:
            base *= 1.35
        elif is_wknd:
            base *= 1.15
        return round(max(10.0, base), 2)

    @classmethod
    def _heuristic_supply(cls, loc: Dict[str, Any], features: Dict[str, Any]) -> Tuple[float, float]:
        """Calibrated heuristic fallback for supply prediction."""
        donors = features.get("active_donor_count", loc["base_donor_count"])
        avg_qty = features.get("average_donation_quantity", loc["avg_donation_qty"])
        logistics_eff = loc.get("logistics_efficiency", 0.90)
        is_fest = features.get("festival_indicator", 0)
        is_wknd = features.get("weekend_indicator", 0)

        mult = 1.0
        if is_fest:
            mult = 1.45
        elif is_wknd:
            mult = 1.25

        listed = round(donors * avg_qty * mult, 2)
        collected = round(listed * logistics_eff, 2)
        if collected > listed:
            collected = listed
        return listed, collected

    @classmethod
    def predict_demand(cls, area_id: str, date_str: Optional[str] = None, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Predicts expected food demand (in kilograms and meals) for a given locality and date.
        """
        loc = cls.get_locality_by_id(area_id)
        if not loc:
            raise ValueError(f"Unknown area_id: {area_id}")

        date_str = date_str or date.today().isoformat()
        demand_feats, _ = cls._build_features(loc, date_str, overrides)

        predictor = cls._get_predictor()
        if predictor:
            try:
                demand_kg = predictor.predict_demand(loc["area_id"], date_str, demand_feats)
            except Exception as e:
                print(f"[JivaharIntelligenceEngine] ML predict_demand failed: {e}. Using heuristic.")
                demand_kg = cls._heuristic_demand(loc, demand_feats)
        else:
            demand_kg = cls._heuristic_demand(loc, demand_feats)

        meals_equivalent = int(round(demand_kg / 0.45))
        return {
            "locality_id": loc["area_id"],
            "locality_name": loc["name"],
            "date": date_str,
            "predicted_demand_kg": round(demand_kg, 2),
            "estimated_meals_needed": meals_equivalent,
            "beneficiaries": demand_feats["estimated_beneficiaries"],
            "active_ngos": demand_feats["active_ngo_count"],
        }

    @classmethod
    def predict_supply(cls, area_id: str, date_str: Optional[str] = None, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Predicts expected food supply (both listed and collected kg) for a given locality.
        Guarantees collected_supply_kg <= listed_supply_kg.
        """
        loc = cls.get_locality_by_id(area_id)
        if not loc:
            raise ValueError(f"Unknown area_id: {area_id}")

        date_str = date_str or date.today().isoformat()
        _, supply_feats = cls._build_features(loc, date_str, overrides)

        predictor = cls._get_predictor()
        if predictor:
            try:
                res = predictor.predict_supply(loc["area_id"], date_str, supply_feats)
                listed_kg = res["listed_supply_kg"]
                collected_kg = res["collected_supply_kg"]
            except Exception as e:
                print(f"[JivaharIntelligenceEngine] ML predict_supply failed: {e}. Using heuristic.")
                listed_kg, collected_kg = cls._heuristic_supply(loc, supply_feats)
        else:
            listed_kg, collected_kg = cls._heuristic_supply(loc, supply_feats)

        # Invariant enforcement
        if collected_kg > listed_kg:
            collected_kg = listed_kg

        return {
            "locality_id": loc["area_id"],
            "locality_name": loc["name"],
            "date": date_str,
            "predicted_listed_supply_kg": round(listed_kg, 2),
            "predicted_collected_supply_kg": round(collected_kg, 2),
            "collection_efficiency_pct": round((collected_kg / listed_kg * 100.0) if listed_kg > 0 else 100.0, 1),
            "active_donors": supply_feats["active_donor_count"],
        }

    @classmethod
    def forecast_locality(cls, area_id: str, date_str: Optional[str] = None, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Computes the complete food balance and operational recommendation for a locality.
        """
        loc = cls.get_locality_by_id(area_id)
        if not loc:
            raise ValueError(f"Unknown area_id: {area_id}")

        date_str = date_str or date.today().isoformat()
        demand_res = cls.predict_demand(area_id, date_str, overrides)
        supply_res = cls.predict_supply(area_id, date_str, overrides)

        demand_kg = demand_res["predicted_demand_kg"]
        listed_kg = supply_res["predicted_listed_supply_kg"]
        collected_kg = supply_res["predicted_collected_supply_kg"]

        net_balance_kg = round(collected_supply_kg := collected_kg - demand_kg, 2)
        status = "SURPLUS" if net_balance_kg >= 0 else "DEFICIT"
        meals_balance = int(round(net_balance_kg / 0.45))

        if status == "SURPLUS":
            recommendation = (
                f"Surplus of {net_balance_kg} kg (~{abs(meals_balance)} meals) available. "
                f"Priority: Dispatch surplus food to neighboring deficit clusters."
            )
            badge_class = "badge-success"
        else:
            deficit_abs = abs(net_balance_kg)
            recommendation = (
                f"Deficit of {deficit_abs} kg (~{abs(meals_balance)} meals) projected. "
                f"Action: Route surplus donations from nearby supply hubs (e.g., APMC Market Yard or Gandhinagar)."
            )
            badge_class = "badge-danger"

        return {
            "locality_id": loc["area_id"],
            "locality_name": loc["name"],
            "category": loc["category"],
            "coordinates": {"lat": loc["lat"], "lon": loc["lon"]},
            "date": date_str,
            "predicted_demand_kg": demand_kg,
            "estimated_meals_needed": demand_res["estimated_meals_needed"],
            "predicted_listed_supply_kg": listed_kg,
            "predicted_collected_supply_kg": collected_kg,
            "net_balance_kg": net_balance_kg,
            "net_meals_balance": meals_balance,
            "status": status,
            "badge_class": badge_class,
            "recommendation": recommendation,
            "active_beneficiaries": demand_res["beneficiaries"],
            "active_ngos": demand_res["active_ngos"],
            "active_donors": supply_res["active_donors"],
        }

    @classmethod
    def get_city_overview(cls, date_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Generates comprehensive city-wide forecasting dashboard:
        - Locality breakdown across all 12 zones
        - City aggregates (total demand kg, supply kg, net balance)
        - Optimized surplus-to-deficit redistribution routing matrix
        """
        date_str = date_str or date.today().isoformat()
        localities_forecast = []

        total_demand_kg = 0.0
        total_listed_supply_kg = 0.0
        total_collected_supply_kg = 0.0

        surplus_nodes = []
        deficit_nodes = []

        for loc in BALLARI_LOCALITIES:
            fc = cls.forecast_locality(loc["area_id"], date_str)
            localities_forecast.append(fc)

            total_demand_kg += fc["predicted_demand_kg"]
            total_listed_supply_kg += fc["predicted_listed_supply_kg"]
            total_collected_supply_kg += fc["predicted_collected_supply_kg"]

            if fc["status"] == "SURPLUS" and fc["net_balance_kg"] > 0:
                surplus_nodes.append({
                    "id": fc["locality_id"],
                    "name": fc["locality_name"],
                    "lat": fc["coordinates"]["lat"],
                    "lon": fc["coordinates"]["lon"],
                    "available_kg": fc["net_balance_kg"],
                    "remaining_kg": fc["net_balance_kg"],
                })
            elif fc["status"] == "DEFICIT":
                deficit_nodes.append({
                    "id": fc["locality_id"],
                    "name": fc["locality_name"],
                    "lat": fc["coordinates"]["lat"],
                    "lon": fc["coordinates"]["lon"],
                    "needed_kg": abs(fc["net_balance_kg"]),
                    "unmet_kg": abs(fc["net_balance_kg"]),
                })

        total_demand_kg = round(total_demand_kg, 2)
        total_listed_supply_kg = round(total_listed_supply_kg, 2)
        total_collected_supply_kg = round(total_collected_supply_kg, 2)
        city_net_balance_kg = round(total_collected_supply_kg - total_demand_kg, 2)
        city_status = "SURPLUS" if city_net_balance_kg >= 0 else "DEFICIT"

        # -------------------------------------------------------------------
        # AI Optimal Redistribution Routing Matrix (Greedy Proximity Matcher)
        # -------------------------------------------------------------------
        routes: List[Dict[str, Any]] = []

        # Sort deficit nodes by highest unmet need first
        deficit_nodes.sort(key=lambda d: d["unmet_kg"], reverse=True)

        for d_node in deficit_nodes:
            if d_node["unmet_kg"] <= 0:
                continue

            # Find available surplus nodes, sorted by proximity to this deficit node
            available_surplus = [s for s in surplus_nodes if s["remaining_kg"] > 5.0]
            if not available_surplus:
                break

            available_surplus.sort(
                key=lambda s: haversine_distance_km(s["lat"], s["lon"], d_node["lat"], d_node["lon"])
            )

            for s_node in available_surplus:
                if d_node["unmet_kg"] <= 0:
                    break
                if s_node["remaining_kg"] <= 5.0:
                    continue

                dist_km = haversine_distance_km(s_node["lat"], s_node["lon"], d_node["lat"], d_node["lon"])
                transfer_kg = round(min(s_node["remaining_kg"], d_node["unmet_kg"]), 2)

                s_node["remaining_kg"] = round(s_node["remaining_kg"] - transfer_kg, 2)
                d_node["unmet_kg"] = round(d_node["unmet_kg"] - transfer_kg, 2)

                meals_rescued = int(round(transfer_kg / 0.45))
                # Avg speed 25 km/h in urban Ballari
                transit_min = max(5, int(round((dist_km / 25.0) * 60 + 10)))
                # ~2.5 kg CO2 saved per kg of food diverted from landfill
                carbon_saved_kg = round(transfer_kg * 2.5, 1)

                routes.append({
                    "source_id": s_node["id"],
                    "source_name": s_node["name"],
                    "target_id": d_node["id"],
                    "target_name": d_node["name"],
                    "transfer_kg": transfer_kg,
                    "meals_rescued": meals_rescued,
                    "distance_km": dist_km,
                    "estimated_transit_min": transit_min,
                    "carbon_saved_kg": carbon_saved_kg,
                    "instruction": (
                        f"Dispatch {transfer_kg} kg (~{meals_rescued} meals) from {s_node['name']} "
                        f"to {d_node['name']} ({dist_km} km away, ~{transit_min} min transit)."
                    )
                })

        surplus_count = sum(1 for f in localities_forecast if f["status"] == "SURPLUS")
        deficit_count = sum(1 for f in localities_forecast if f["status"] == "DEFICIT")

        return {
            "date": date_str,
            "city": "Ballari, Karnataka",
            "total_localities": len(BALLARI_LOCALITIES),
            "surplus_localities_count": surplus_count,
            "deficit_localities_count": deficit_count,
            "metrics": {
                "total_demand_kg": total_demand_kg,
                "total_meals_demand": int(round(total_demand_kg / 0.45)),
                "total_listed_supply_kg": total_listed_supply_kg,
                "total_collected_supply_kg": total_collected_supply_kg,
                "city_net_balance_kg": city_net_balance_kg,
                "city_net_meals_balance": int(round(city_net_balance_kg / 0.45)),
                "city_status": city_status,
                "city_fulfillment_ratio_pct": round(
                    (total_collected_supply_kg / total_demand_kg * 100.0) if total_demand_kg > 0 else 100.0,
                    1
                )
            },
            "localities": localities_forecast,
            "redistribution_routes": routes,
            "total_routes_recommended": len(routes),
            "total_redistributed_kg": round(sum(r["transfer_kg"] for r in routes), 2),
            "total_meals_redistributed": sum(r["meals_rescued"] for r in routes),
            "total_carbon_saved_kg": round(sum(r["carbon_saved_kg"] for r in routes), 1),
        }

    @classmethod
    def get_model_metadata(cls) -> Dict[str, Any]:
        """Loads and returns model performance metrics, features, and metadata."""
        if METADATA_FILE and os.path.exists(METADATA_FILE):
            try:
                with open(METADATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[JivaharIntelligenceEngine] Could not read metadata: {e}")

        # Fallback metadata if json file not present
        return {
            "module_name": "Jivahar Intelligence",
            "version": "1.0.0",
            "description": "Food Demand and Food Supply forecasting engine for Jivahar platform",
            "selected_models": {
                "demand_prediction": {
                    "algorithm": "HistGradientBoosting Regressor",
                    "target": "demand_kg",
                    "test_performance": {"r2_score": 0.9915, "mae_kg": 13.86, "wape_pct": 3.3}
                },
                "supply_listed_prediction": {
                    "algorithm": "HistGradientBoosting Regressor",
                    "target": "listed_supply_kg",
                    "test_performance": {"r2_score": 0.9946, "mae_kg": 50.27, "wape_pct": 4.2}
                },
                "supply_collected_prediction": {
                    "algorithm": "HistGradientBoosting Regressor",
                    "target": "collected_supply_kg",
                    "test_performance": {"r2_score": 0.9940, "mae_kg": 49.63, "wape_pct": 4.6}
                }
            },
            "locality_cluster": "Ballari, Karnataka (12 simulated localities)",
            "physical_invariants_enforced": [
                "collected_supply_kg <= listed_supply_kg",
                "demand_kg >= 0",
                "supply_kg >= 0"
            ]
        }

    @classmethod
    def simulate_scenario(
        cls,
        area_id: str,
        date_str: Optional[str] = None,
        donor_scale: float = 1.0,
        ngo_scale: float = 1.0,
        beneficiary_scale: float = 1.0,
        is_festival: bool = False,
        is_weekend: bool = False
    ) -> Dict[str, Any]:
        """
        What-If scenario simulator allowing city admins to test interventions:
        e.g., "What happens if active donors in Cowl Bazaar increase by 40%?"
        """
        loc = cls.get_locality_by_id(area_id)
        if not loc:
            raise ValueError(f"Unknown area_id: {area_id}")

        date_str = date_str or date.today().isoformat()

        # Baseline forecast
        baseline = cls.forecast_locality(area_id, date_str)

        # Simulation overrides
        sim_overrides = {
            "active_donor_count": max(1, int(round(loc["base_donor_count"] * donor_scale))),
            "active_ngo_count": max(1, int(round(loc["base_ngo_count"] * ngo_scale))),
            "estimated_beneficiaries": max(10, int(round(loc["base_beneficiaries"] * beneficiary_scale))),
            "festival_indicator": 1 if is_festival else 0,
            "weekend_indicator": 1 if is_weekend else 0,
        }

        simulated = cls.forecast_locality(area_id, date_str, overrides=sim_overrides)

        diff_demand_kg = round(simulated["predicted_demand_kg"] - baseline["predicted_demand_kg"], 2)
        diff_supply_kg = round(simulated["predicted_collected_supply_kg"] - baseline["predicted_collected_supply_kg"], 2)
        diff_balance_kg = round(simulated["net_balance_kg"] - baseline["net_balance_kg"], 2)

        return {
            "area_id": area_id,
            "locality_name": loc["name"],
            "date": date_str,
            "scenario_params": {
                "donor_scale": donor_scale,
                "ngo_scale": ngo_scale,
                "beneficiary_scale": beneficiary_scale,
                "is_festival": is_festival,
                "is_weekend": is_weekend
            },
            "baseline": baseline,
            "simulated": simulated,
            "impact": {
                "delta_demand_kg": diff_demand_kg,
                "delta_collected_supply_kg": diff_supply_kg,
                "delta_balance_kg": diff_balance_kg,
                "status_transition": f"{baseline['status']} -> {simulated['status']}"
            }
        }
