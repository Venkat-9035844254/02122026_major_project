"""
Jivahar Intelligence - Standalone Verification & Inference Test Script
======================================================================
Tests:
1. Loading serialized models from models/ directory.
2. Demand prediction for sample Ballari localities.
3. Supply prediction (verifying collected_supply <= listed_supply constraint).
4. Full Food Balance & Redistribution routing decision.
"""

import os
import sys
import json

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from src.predict import (
    JivaharPredictor,
    predict_demand,
    predict_supply,
    forecast_food_balance
)


def run_tests():
    print("=" * 80)
    print("JIVAHAR INTELLIGENCE - STANDALONE INFERENCE VERIFICATION")
    print("=" * 80)

    models_dir = os.path.join(CURRENT_DIR, "models")
    print(f"Loading models from: {models_dir}")
    predictor = JivaharPredictor(models_dir=models_dir)
    print("Models and preprocessors loaded successfully!")

    # Test Case 1: Gandhinagar (Commercial surplus area)
    print("\n--- Test Case 1: Commercial Hub (Gandhinagar) ---")
    gandhinagar_demand = {
        "population": 46000,
        "population_density": 8200,
        "active_ngo_count": 5,
        "estimated_beneficiaries": 680,
        "average_meals_per_day": 2.1,
        "distribution_frequency": 6,
        "previous_demand": 595.0,
        "historical_demand_average": 590.0
    }
    gandhinagar_supply = {
        "active_donor_count": 28,
        "average_donation_quantity": 42.0,
        "donation_frequency": 6,
        "previous_listed_supply": 1180.0,
        "historical_supply_average": 1150.0
    }

    res_1 = predictor.forecast_food_balance(
        area_id="LOC_01_GANDHINAGAR",
        date="2026-03-15",
        demand_features=gandhinagar_demand,
        supply_features=gandhinagar_supply
    )
    print(json.dumps(res_1, indent=2))
    assert res_1["predicted_collected_supply_kg"] <= res_1["predicted_listed_supply_kg"], "Physical invariant violated!"

    # Test Case 2: Cowl Bazaar (High-density vulnerable community - deficit area)
    print("\n--- Test Case 2: Vulnerable Community (Cowl Bazaar) ---")
    cowl_demand = {
        "population": 54000,
        "population_density": 13500,
        "active_ngo_count": 7,
        "estimated_beneficiaries": 940,
        "average_meals_per_day": 2.2,
        "distribution_frequency": 7,
        "previous_demand": 880.0,
        "historical_demand_average": 870.0
    }
    cowl_supply = {
        "active_donor_count": 22,
        "average_donation_quantity": 36.0,
        "donation_frequency": 5,
        "previous_listed_supply": 790.0,
        "historical_supply_average": 780.0
    }

    res_2 = predictor.forecast_food_balance(
        area_id="LOC_02_COWL_BAZAAR",
        date="2026-03-15",
        demand_features=cowl_demand,
        supply_features=cowl_supply
    )
    print(json.dumps(res_2, indent=2))
    assert res_2["predicted_collected_supply_kg"] <= res_2["predicted_listed_supply_kg"], "Physical invariant violated!"

    # Test Case 3: APMC Market Yard (Wholesale produce hub - extreme surplus)
    print("\n--- Test Case 3: APMC Market Yard (Wholesale Hub) ---")
    apmc_demand = {
        "population": 16000,
        "population_density": 3200,
        "active_ngo_count": 2,
        "estimated_beneficiaries": 260,
        "average_meals_per_day": 1.9,
        "distribution_frequency": 5,
        "previous_demand": 210.0,
        "historical_demand_average": 205.0
    }
    apmc_supply = {
        "active_donor_count": 48,
        "average_donation_quantity": 78.0,
        "donation_frequency": 7,
        "previous_listed_supply": 3800.0,
        "historical_supply_average": 3750.0
    }

    res_3 = predictor.forecast_food_balance(
        area_id="LOC_12_APMC_YARD",
        date="2026-03-15",
        demand_features=apmc_demand,
        supply_features=apmc_supply
    )
    print(json.dumps(res_3, indent=2))
    assert res_3["predicted_collected_supply_kg"] <= res_3["predicted_listed_supply_kg"], "Physical invariant violated!"

    # Test Case 4: Millerpet (High Demand, Low Local Donations - DEFICIT scenario)
    print("\n--- Test Case 4: Deficit Area (Millerpet) ---")
    miller_demand = {
        "population": 29000,
        "population_density": 11200,
        "active_ngo_count": 4,
        "estimated_beneficiaries": 590,
        "average_meals_per_day": 2.1,
        "distribution_frequency": 6,
        "previous_demand": 520.0,
        "historical_demand_average": 515.0
    }
    miller_supply = {
        "active_donor_count": 6,
        "average_donation_quantity": 22.0,
        "donation_frequency": 3,
        "previous_listed_supply": 140.0,
        "historical_supply_average": 135.0
    }

    res_4 = predictor.forecast_food_balance(
        area_id="LOC_05_MILLERPET",
        date="2026-03-16",
        demand_features=miller_demand,
        supply_features=miller_supply
    )
    print(json.dumps(res_4, indent=2))
    assert res_4["status"] == "DEFICIT", "Expected DEFICIT status!"
    assert res_4["predicted_collected_supply_kg"] <= res_4["predicted_listed_supply_kg"], "Physical invariant violated!"

    print("\n" + "=" * 80)
    print("ALL VERIFICATION INFERENCE TESTS PASSED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    run_tests()
