"""
Comprehensive Test Suite for Q1 Research Roadmap Features
==========================================================
Verifies F0, F3, F5, F6, F7, F8, F9, F10, F11, F12, and F15 algorithmic engines
and their corresponding Flask REST API endpoints.
"""

import unittest
import json
from datetime import datetime, timezone

# Import all 11 research engines
from ecosystem_simulator import EcosystemSimulator, SimulatedDonation, SimulatedNGO
from spoilage_aware_dispatch_engine import SpoilageAwareDispatchEngine
from probabilistic_forecasting_engine import ProbabilisticForecastingEngine
from robust_trust_engine import RobustTrustEngine
from nutrition_matching_engine import NutritionMatchingEngine
from recovery_hierarchy_triage_engine import RecoveryHierarchyTriageEngine
from compost_digital_twin_engine import CompostDigitalTwinEngine
from lca_environmental_engine import LCAEnvironmentalEngine
from grounded_rag_assistant import GroundedRAGAssistant
from privacy_and_audit_engine import PrivacyAndAuditEngine
from anticipatory_surplus_engine import AnticipatorySurplusEngine


class MockMongoCollection:
    def __init__(self, data=None):
        self.data = data or []

    def find_one(self, *args, **kwargs):
        return None

    def insert_one(self, doc):
        self.data.append(doc)
        class Res:
            inserted_id = "mock_obj_id"
        return Res()

    def count_documents(self, *args, **kwargs):
        return 12


class TestQ1ResearchSuite(unittest.TestCase):

    # ---------------- F0 Tests ----------------
    def test_f0_simulator_benchmark(self):
        """Verifies multi-seed discrete event simulation benchmark runs across 5 policies."""
        res = EcosystemSimulator.run_benchmark(num_seeds=3, donations_per_day=10, ambient_temp_c=32.0)
        self.assertEqual(res["simulation_seeds"], 3)
        self.assertIn("summary", res)
        self.assertIn("acceptance_and_spoilage_aware", res["summary"])
        self.assertIn("oracle_upper_bound", res["summary"])
        self.assertIn("nearest_first_cascade", res["summary"])
        
        aware = res["summary"]["acceptance_and_spoilage_aware"]
        self.assertGreaterEqual(aware["mean_rescue_rate_pct"], 0.0)
        self.assertLessEqual(aware["mean_rescue_rate_pct"], 100.0)
        self.assertTrue(len(aware["ci_95"]) == 2)

    # ---------------- F3 Tests ----------------
    def test_f3_spoilage_aware_dispatch(self):
        """Verifies acceptance probability calculation and dynamic top-k planning."""
        # Test urgent safe window (<1.5h) triggers k=3
        urgent_plan = SpoilageAwareDispatchEngine.plan_top_k_parallel_dispatch(
            donor_lat=15.148, donor_lon=76.920, donation_qty_kg=20.0, remaining_safe_hours=1.2
        )
        self.assertEqual(urgent_plan["recommended_parallel_k"], 3)
        self.assertEqual(urgent_plan["urgency_tier"], "URGENT_PARALLEL_BROADCAST")
        self.assertGreater(urgent_plan["joint_rescue_probability"], 0.70)

        # Test fresh window (>3.5h) triggers focused k=1
        fresh_plan = SpoilageAwareDispatchEngine.plan_top_k_parallel_dispatch(
            donor_lat=15.148, donor_lon=76.920, donation_qty_kg=20.0, remaining_safe_hours=4.5
        )
        self.assertEqual(fresh_plan["recommended_parallel_k"], 1)
        self.assertEqual(fresh_plan["urgency_tier"], "FRESH_TARGETED")

    def test_f3_batch_pickups(self):
        """Verifies co-located donation clustering within 1.5 km."""
        donations = [
            {"id": "d1", "lat": 15.148, "lon": 76.920, "quantity_kg": 15.0, "remaining_safe_hours": 3.0},
            {"id": "d2", "lat": 15.149, "lon": 76.921, "quantity_kg": 20.0, "remaining_safe_hours": 3.2},
            {"id": "d3", "lat": 15.190, "lon": 76.850, "quantity_kg": 10.0, "remaining_safe_hours": 2.5}  # Far away
        ]
        clusters = SpoilageAwareDispatchEngine.consolidate_batch_pickups(donations, max_cluster_radius_km=1.5)
        self.assertEqual(len(clusters), 2)
        # First cluster combines d1 and d2
        self.assertEqual(clusters[0]["donation_count"], 2)
        self.assertEqual(clusters[0]["total_quantity_kg"], 35.0)

    # ---------------- F5 Tests ----------------
    def test_f5_probabilistic_quantiles(self):
        """Verifies calibrated quantile monotonicity (p10 <= p50 <= p90) and SHAP attribution."""
        pred = ProbabilisticForecastingEngine.predict_quantiles(
            locality_id="LOC_01_GANDHINAGAR", day_of_week=5, is_event=True, ambient_temp_c=34.0
        )
        q = pred["quantiles"]
        self.assertLessEqual(q["p10_lower_bound_kg"], q["p50_median_forecast_kg"])
        self.assertLessEqual(q["p50_median_forecast_kg"], q["p90_upper_surge_kg"])
        self.assertGreater(pred["uncertainty_spread_kg"], 0.0)
        self.assertIn("baseline_locality", pred["explainability_attribution"])
        self.assertIn("day_of_week_effect", pred["explainability_attribution"])

    def test_f5_rolling_origin_cv(self):
        """Verifies rolling-origin time-series cross-validation calibration."""
        cv = ProbabilisticForecastingEngine.evaluate_rolling_origin_cv("LOC_01_GANDHINAGAR", n_splits=3)
        m = cv["metrics"]
        self.assertGreater(m["model_mae_kg"], 0.0)
        self.assertGreater(m["pinball_loss_q50"], 0.0)
        self.assertGreater(m["empirical_80pct_interval_coverage"], 50.0)

    # ---------------- F6 Tests ----------------
    def test_f6_beta_prior_and_time_decay(self):
        """Verifies corrected Beta(10,2) baseline (83.33%) and time decay."""
        # Empty ratings must return exactly 83.33%
        res_empty = RobustTrustEngine.calculate_bayesian_trust([])
        self.assertEqual(res_empty["trust_score"], 83.33)
        self.assertEqual(res_empty["alpha"], 10.0)
        self.assertEqual(res_empty["beta"], 2.0)

        # Rating series with high score
        now = datetime.now(timezone.utc)
        ratings = [
            {"rating": 5, "reviewer_id": "ngo1", "timestamp": now.isoformat(), "verified_transaction": True},
            {"rating": 5, "reviewer_id": "ngo2", "timestamp": now.isoformat(), "verified_transaction": True}
        ]
        res = RobustTrustEngine.calculate_bayesian_trust(ratings)
        self.assertGreater(res["trust_score"], 83.33)

    def test_f6_adversarial_attack_defense(self):
        """Verifies defense attenuation against Sybil bot attack."""
        sim = RobustTrustEngine.simulate_adversarial_attack([], attack_type="sybil_inflation", n_attackers=10)
        self.assertTrue(sim["attack_damped"])
        self.assertGreater(sim["distortion_prevented_pct"], 80.0)
        self.assertIn("BURST_COLLUSION_CLUSTER", sim["anomaly_flags_triggered"][0])

    # ---------------- F7 Tests ----------------
    def test_f7_nutrition_and_matching(self):
        """Verifies ICMR-NIN 2017 nutritional calculation and dietary filtering."""
        # Nutrient profile
        profile = NutritionMatchingEngine.analyze_nutritional_content("Roti / Whole Wheat Chapati", quantity_kg=10.0)
        self.assertGreater(profile["macronutrients"]["total_energy_kcal"], 20000.0)
        self.assertGreater(profile["macronutrients"]["total_protein_g"], 500.0)
        self.assertIn("Gluten", profile["dietary_attributes"]["allergens"])

        # Matching to beneficiaries
        matches = NutritionMatchingEngine.match_donation_to_beneficiaries("Paneer Butter Masala", 15.0)
        self.assertTrue(len(matches) > 0)
        # Paneer contains onion/garlic/dairy, so Jain center is filtered or penalised
        jain_entry = next((m for m in matches if "Jain" in m.get("ngo_name", "")), None)
        if jain_entry:
            self.assertEqual(jain_entry.get("compatibility_status"), "INCOMPATIBLE_DIETARY_RESTRICTION")

    # ---------------- F8 Tests ----------------
    def test_f8_recovery_hierarchy_triage(self):
        """Verifies 4-tier triage: fresh to human, spoiled to biogas/compost."""
        # Tier 1 Human
        t1 = RecoveryHierarchyTriageEngine.triage_consignment("Cooked Rice", 25.0, remaining_safe_hours=3.0)
        self.assertEqual(t1["assigned_tier"], "TIER_1_HUMAN")
        self.assertEqual(t1["hierarchy_level"], 1)

        # Tier 3 Biogas (perished oily curry)
        t3 = RecoveryHierarchyTriageEngine.triage_consignment("Spoiled Vegetable Curry", 25.0, remaining_safe_hours=0.0, oil_grease_level="HIGH")
        self.assertIn(t3["assigned_tier"], ["TIER_3_BIOGAS", "TIER_4_COMPOST"])
        self.assertFalse(t3["safety_gate_passed"])

    # ---------------- F9 Tests ----------------
    def test_f9_compost_digital_twin_and_fco(self):
        """Verifies 42-day thermal simulation and FCO 55°C 3-day compliance."""
        sim = CompostDigitalTwinEngine.simulate_windrow_batch(feedstock_kg=1000.0, duration_days=42)
        fco = sim["fco_compliance"]
        self.assertTrue(fco["is_fco_compliant"])
        self.assertGreaterEqual(fco["max_consecutive_days_above_55c"], 3)
        self.assertEqual(fco["pathogen_eradication_status"], "CERTIFIED_SAFE")
        self.assertEqual(sim["quality_grade"], "GRADE_A_CITY_COMPOST")
        self.assertTrue(len(sim["daily_trajectory"]) == 42)

    # ---------------- F10 Tests ----------------
    def test_f10_lca_and_monte_carlo(self):
        """Verifies IPCC FOD avoided methane LCA and 10,000-draw Monte Carlo."""
        # Deterministic LCA
        lca = LCAEnvironmentalEngine.calculate_deterministic_lca(food_saved_kg=100.0, transport_distance_km=5.0)
        self.assertGreater(lca["net_carbon_abated_kg_co2e"], 100.0)
        self.assertGreater(lca["mature_tree_seedling_years_equivalent"], 4.0)

        # Monte Carlo
        mc = LCAEnvironmentalEngine.run_monte_carlo_uncertainty(food_saved_kg=100.0, n_draws=2000)
        self.assertTrue(mc["is_statistically_significant_abatement"])
        ci = mc["confidence_interval_95"]
        self.assertLess(ci["lower_p2_5_kg_co2e"], ci["median_p50_kg_co2e"])
        self.assertLess(ci["median_p50_kg_co2e"], ci["upper_p97_5_kg_co2e"])

    # ---------------- F11 Tests ----------------
    def test_f11_grounded_rag_assistant(self):
        """Verifies grounded assistant retrieves FSSAI regulations with citations."""
        ans = GroundedRAGAssistant.answer_query("What temperature must hot cooked food be held at?")
        self.assertGreaterEqual(ans["faithfulness_score"], 0.70)
        self.assertTrue(ans["is_auditable_and_grounded"])
        self.assertTrue(len(ans["citations"]) > 0)
        self.assertIn("FSSAI", ans["citations"][0])

    # ---------------- F12 Tests ----------------
    def test_f12_privacy_and_audit_blockchain(self):
        """Verifies Laplace DP noise and SHA-256 blockchain tamper detection."""
        # DP
        dp = PrivacyAndAuditEngine.apply_laplace_dp_to_metric(100.0, sensitivity=20.0, epsilon=1.0, seed=42)
        self.assertEqual(dp["true_value"], 100.0)
        self.assertNotEqual(dp["noisy_value"], 100.0)

        # Blockchain audit
        ledger = PrivacyAndAuditEngine()
        ledger.record_audit_event("DONATION_REGISTERED", "DONOR_01", {"kg": 50})
        ledger.record_audit_event("TRIAGE_VERIFIED", "AI_DISPATCHER", {"tier": "TIER_1_HUMAN"})
        check_ok = ledger.verify_chain_integrity()
        self.assertTrue(check_ok["is_valid"])
        self.assertEqual(check_ok["total_blocks_verified"], 3)

        # Tamper simulation
        ledger.chain[1]["payload"]["kg"] = 9999
        check_tampered = ledger.verify_chain_integrity()
        self.assertFalse(check_tampered["is_valid"])
        self.assertEqual(check_tampered["tampered_block_index"], 1)

    # ---------------- F15 Tests ----------------
    def test_f15_anticipatory_surplus_and_pre_positioning(self):
        """Verifies dual-head surplus prediction and courier staging centroid."""
        pred = AnticipatorySurplusEngine.predict_venue_surplus("VENUE_01_ROYAL_PALACE", "2026-11-15")
        self.assertGreater(pred["head_1_classification"]["surplus_occurrence_probability"], 0.70)
        self.assertGreater(pred["head_2_regression"]["expected_surplus_kg"], 50.0)

        plan = AnticipatorySurplusEngine.plan_courier_pre_positioning("2026-11-15", available_couriers=6)
        self.assertGreater(plan["total_anticipated_surplus_kg"], 100.0)
        self.assertIn("lat", plan["optimal_network_staging_centroid"])
        self.assertIn("lon", plan["optimal_network_staging_centroid"])


class TestQ1FlaskAPIRoutes(unittest.TestCase):

    def setUp(self):
        import app as flask_app_module
        # Mock mongodb collections to avoid socket timeout during API tests
        flask_app_module.users_collection = MockMongoCollection()
        flask_app_module.donations_collection = MockMongoCollection()
        flask_app_module.feedbacks_collection = MockMongoCollection()
        flask_app_module.admin_audit_logs = MockMongoCollection()
        flask_app_module.app.config['TESTING'] = True
        self.client = flask_app_module.app.test_client()

    def test_q1_health_endpoint(self):
        res = self.client.get('/api/q1/health')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(len(data["active_modules"]), 11)

    def test_f3_dispatch_endpoint(self):
        payload = {"donor_lat": 15.148, "donor_lon": 76.920, "quantity_kg": 30.0, "remaining_safe_hours": 1.4}
        res = self.client.post('/api/q1/f3/dispatch-plan', json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["dispatch_plan"]["recommended_parallel_k"], 3)

    def test_f5_quantiles_endpoint(self):
        res = self.client.get('/api/q1/f5/quantiles?locality_id=LOC_01_GANDHINAGAR&day_of_week=5')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("quantiles", data["quantile_forecast"])

    def test_f6_trust_endpoint(self):
        res = self.client.post('/api/q1/f6/trust-score', json={"ratings": []})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["trust_assessment"]["trust_score"], 83.33)

    def test_f7_nutrition_endpoint(self):
        res = self.client.post('/api/q1/f7/nutrition-analysis', json={"food_name": "Cooked Rice", "quantity_kg": 20.0})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["nutrition_profile"]["matched_icmr_dish"], "Cooked Rice")

    def test_f8_triage_endpoint(self):
        payload = {"food_name": "Fresh Pulao", "quantity_kg": 30.0, "remaining_safe_hours": 3.0}
        res = self.client.post('/api/q1/f8/triage-consignment', json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["triage"]["assigned_tier"], "TIER_1_HUMAN")

    def test_f9_compost_endpoint(self):
        payload = {"feedstock_kg": 500.0, "duration_days": 42}
        res = self.client.post('/api/q1/f9/simulate-compost', json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["digital_twin"]["fco_compliance"]["is_fco_compliant"])

    def test_f10_lca_endpoint(self):
        payload = {"food_saved_kg": 50.0, "transport_distance_km": 5.0}
        res = self.client.post('/api/q1/f10/lca-carbon', json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreater(data["lca"]["net_carbon_abated_kg_co2e"], 50.0)

    def test_f11_ask_endpoint(self):
        res = self.client.post('/api/q1/f11/ask', json={"query": "What are temperature holding rules?", "lang": "en"})
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["assistant_response"]["is_auditable_and_grounded"])

    def test_f12_verify_chain_endpoint(self):
        res = self.client.get('/api/q1/f12/verify-chain')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["integrity_verification"]["is_valid"])

    def test_f15_predict_venue_endpoint(self):
        res = self.client.get('/api/q1/f15/predict-venue?venue_id=VENUE_01_ROYAL_PALACE&target_date=2026-11-15')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["venue_prediction"]["head_1_classification"]["is_high_probability_surge"])


if __name__ == '__main__':
    unittest.main()
