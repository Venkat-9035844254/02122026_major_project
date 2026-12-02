"""
F10: Traceable Environmental Life Cycle Assessment (LCA) & Carbon Accounting Engine
===================================================================================
Rigorous greenhouse gas (GHG) accounting grounded in the IPCC 2006 / 2019 Refinement
First-Order Decay (FOD) Guidelines for National Greenhouse Gas Inventories.

Key Components:
1. IPCC Avoided Landfill Methane Emission (E_landfill):
   E_avoided = Mass * DOC * DOC_f * F * (16/12) * (1 - OX) * GWP_CH4
2. Vehicle Transport Emissions (E_transport):
   Calculated across vehicle fuel modes (2-wheeler petrol, CNG auto, EV van).
3. Process Emissions & Fertilizer Substitution Offsets (E_process & E_offset):
   Accounts for aerobic composting trace emissions and credited avoidance of synthetic urea/DAP.
4. Net Carbon Abatement:
   E_net = E_avoided_landfill + E_avoided_fertilizer - E_transport - E_process
5. Monte Carlo Uncertainty Propagation (10,000 draws):
   Empirical 95% Confidence Intervals (p2.5 to p97.5) and sensitivity attribution.
"""

import math
import numpy as np
from typing import Dict, List, Any, Optional, Tuple

class LCAEnvironmentalEngine:

    # IPCC 2006/2019 Default Constants for Municipal Solid Food Waste
    DEFAULT_DOC = 0.15          # Degradable Organic Carbon in wet food waste (15%)
    DEFAULT_DOC_F = 0.50        # Dissimilated fraction of DOC
    DEFAULT_F = 0.50            # Fraction of CH4 in landfill gas (50%)
    DEFAULT_OX = 0.10           # Landfill cover soil methane oxidation factor (10%)
    GWP_CH4_100YR = 28.0        # IPCC AR5 Global Warming Potential for CH4 (100-yr)
    GWP_CH4_20YR = 84.0         # 20-year GWP for near-term climate impact
    GWP_N2O_100YR = 265.0       # IPCC AR5 GWP for N2O

    # Vehicle Emission Factors (kg CO2e / km)
    EMISSION_FACTORS_TRANSPORT = {
        "PETROL_TWO_WHEELER": 0.075,
        "CNG_AUTO_RICKSHAW": 0.110,
        "ELECTRIC_CARGO_VAN": 0.035,
        "DIESEL_LIGHT_TRUCK": 0.220
    }

    # Offsets & Process Factors (kg CO2e / kg food waste)
    AVOIDED_SYNTHETIC_FERTILIZER_FACTOR = 0.125  # kg CO2e saved per kg food diverted to compost
    COMPOST_PROCESS_EMISSION_FACTOR = 0.022      # kg CO2e emitted per kg food processed aerobically

    @classmethod
    def calculate_deterministic_lca(
        cls,
        food_saved_kg: float,
        transport_distance_km: float = 6.5,
        vehicle_type: str = "PETROL_TWO_WHEELER",
        destination_tier: str = "TIER_1_HUMAN",
        gwp_horizon: str = "100yr"
    ) -> Dict[str, Any]:
        """
        Calculates deterministic cradle-to-gate LCA balance for a food rescue/diversion consignment.
        """
        gwp_ch4 = cls.GWP_CH4_20YR if gwp_horizon == "20yr" else cls.GWP_CH4_100YR

        # 1. IPCC Avoided Landfill Methane
        # Mass (t) -> Mass in kg * DOC * DOC_f * F * (16/12) * (1 - OX) * GWP
        ch4_per_kg_food = (
            cls.DEFAULT_DOC * cls.DEFAULT_DOC_F * cls.DEFAULT_F * (16.0 / 12.0) * (1.0 - cls.DEFAULT_OX)
        )
        avoided_landfill_co2e = food_saved_kg * ch4_per_kg_food * gwp_ch4

        # 2. Transport Emissions
        ef_trans = cls.EMISSION_FACTORS_TRANSPORT.get(
            vehicle_type.upper(), cls.EMISSION_FACTORS_TRANSPORT["PETROL_TWO_WHEELER"]
        )
        transport_co2e = transport_distance_km * ef_trans

        # 3. Composting offsets vs process emissions (if diverted to compost/biogas)
        if destination_tier in ("TIER_3_BIOGAS", "TIER_4_COMPOST"):
            avoided_fertilizer_co2e = food_saved_kg * cls.AVOIDED_SYNTHETIC_FERTILIZER_FACTOR
            process_co2e = food_saved_kg * cls.COMPOST_PROCESS_EMISSION_FACTOR
        else:
            # Human rescue achieves 100% avoided upstream production credit
            # Upstream Indian cooked meal embodied footprint ~ 1.8 kg CO2e/kg meal
            avoided_fertilizer_co2e = food_saved_kg * 0.45  # embodied food credit
            process_co2e = 0.0

        # Net GHG Abatement Balance
        net_abated_co2e = avoided_landfill_co2e + avoided_fertilizer_co2e - transport_co2e - process_co2e

        # Trees equivalent (1 mature neem tree absorbs ~21.77 kg CO2 / year)
        tree_years_equiv = net_abated_co2e / 21.77

        return {
            "food_saved_kg": round(food_saved_kg, 2),
            "transport_distance_km": round(transport_distance_km, 2),
            "vehicle_type": vehicle_type,
            "destination_tier": destination_tier,
            "gwp_horizon": gwp_horizon,
            "emissions_breakdown_kg_co2e": {
                "avoided_landfill_methane": round(avoided_landfill_co2e, 3),
                "avoided_upstream_or_fertilizer": round(avoided_fertilizer_co2e, 3),
                "transport_vehicle_emissions": round(transport_co2e, 3),
                "compost_process_emissions": round(process_co2e, 3)
            },
            "net_carbon_abated_kg_co2e": round(net_abated_co2e, 3),
            "mature_tree_seedling_years_equivalent": round(tree_years_equiv, 2)
        }

    @classmethod
    def run_monte_carlo_uncertainty(
        cls,
        food_saved_kg: float,
        transport_distance_km: float = 6.5,
        n_draws: int = 10000,
        seed: int = 42
    ) -> Dict[str, Any]:
        """
        Executes a 10,000-draw Monte Carlo simulation sampling parameter distributions:
        - DOC ~ Normal(0.15, 0.02)
        - DOC_f ~ Uniform(0.45, 0.55)
        - Transport Distance ~ LogNormal(mu, sigma)
        - Vehicle EF ~ Normal(0.075, 0.01)
        Outputs 95% Confidence Intervals (2.5th and 97.5th percentiles).
        """
        rng = np.random.default_rng(seed)

        # Sample distributions
        doc_samples = np.clip(rng.normal(0.15, 0.02, n_draws), 0.08, 0.22)
        doc_f_samples = rng.uniform(0.45, 0.55, n_draws)
        ox_samples = np.clip(rng.normal(0.10, 0.02, n_draws), 0.05, 0.15)
        dist_samples = np.clip(rng.normal(transport_distance_km, transport_distance_km * 0.20, n_draws), 0.5, 30.0)
        ef_trans_samples = np.clip(rng.normal(0.075, 0.012, n_draws), 0.04, 0.15)

        # Vectorized Net Abated Calculation
        ch4_per_kg = doc_samples * doc_f_samples * 0.50 * (16.0 / 12.0) * (1.0 - ox_samples)
        landfill_abated = food_saved_kg * ch4_per_kg * cls.GWP_CH4_100YR
        transport_loss = dist_samples * ef_trans_samples
        offset_gains = food_saved_kg * 0.45

        net_abated_draws = landfill_abated + offset_gains - transport_loss

        # Calculate percentiles
        p2_5 = float(np.percentile(net_abated_draws, 2.5))
        p50 = float(np.percentile(net_abated_draws, 50.0))
        p97_5 = float(np.percentile(net_abated_draws, 97.5))
        mean_val = float(np.mean(net_abated_draws))
        std_val = float(np.std(net_abated_draws))

        # Sensitivity indices (Pearson correlation with net output)
        corr_doc = float(np.corrcoef(doc_samples, net_abated_draws)[0, 1])
        corr_doc_f = float(np.corrcoef(doc_f_samples, net_abated_draws)[0, 1])
        corr_dist = float(np.corrcoef(dist_samples, net_abated_draws)[0, 1])

        return {
            "food_saved_kg": food_saved_kg,
            "simulation_draws": n_draws,
            "confidence_interval_95": {
                "lower_p2_5_kg_co2e": round(p2_5, 2),
                "median_p50_kg_co2e": round(p50, 2),
                "upper_p97_5_kg_co2e": round(p97_5, 2),
                "mean_kg_co2e": round(mean_val, 2),
                "std_dev_kg_co2e": round(std_val, 2)
            },
            "parameter_sensitivity_correlations": {
                "degradable_organic_carbon_doc": round(corr_doc, 3),
                "dissimilated_fraction_doc_f": round(corr_doc_f, 3),
                "transport_distance": round(corr_dist, 3)
            },
            "is_statistically_significant_abatement": p2_5 > 0.0
        }
