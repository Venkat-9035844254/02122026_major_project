"""
Unit & Integration Tests for Jivahar Intelligence Engine & Forecasting APIs
"""
import unittest
import json
from intelligence_engine import (
    JivaharIntelligenceEngine,
    BALLARI_LOCALITIES,
    haversine_distance_km
)


class TestJivaharIntelligenceEngineMath(unittest.TestCase):

    def test_locality_catalog_count_and_schema(self):
        """Catalog must contain exactly 12 Ballari localities with complete metadata."""
        localities = JivaharIntelligenceEngine.get_localities()
        self.assertEqual(len(localities), 12)
        for loc in localities:
            self.assertTrue(loc["area_id"].startswith("LOC_"))
            self.assertIn("name", loc)
            self.assertIn("lat", loc)
            self.assertIn("lon", loc)
            self.assertIn("population", loc)
            self.assertIn("base_beneficiaries", loc)
            self.assertIn("base_donor_count", loc)

    def test_haversine_distance(self):
        """Distance between Gandhinagar and Cowl Bazaar should be ~1.58 km."""
        d = haversine_distance_km(15.1450, 76.9180, 15.1320, 76.9240)
        self.assertAlmostEqual(d, 1.58, delta=0.2)

    def test_locality_resolution(self):
        """Resolves by canonical ID, substring name, and GPS coordinates."""
        # By ID
        loc1 = JivaharIntelligenceEngine.resolve_locality(query="LOC_02_COWL_BAZAAR")
        self.assertEqual(loc1["area_id"], "LOC_02_COWL_BAZAAR")

        # By text name
        loc2 = JivaharIntelligenceEngine.resolve_locality(query="gandhinagar")
        self.assertEqual(loc2["area_id"], "LOC_01_GANDHINAGAR")

        # By GPS proximity (near APMC Market Yard 15.172, 76.878)
        loc3 = JivaharIntelligenceEngine.resolve_locality(lat=15.1719, lon=76.8782)
        self.assertEqual(loc3["area_id"], "LOC_12_APMC_YARD")

    def test_demand_prediction_bounds(self):
        """Demand prediction must be non-negative and return valid meal counts."""
        res = JivaharIntelligenceEngine.predict_demand("LOC_01_GANDHINAGAR", "2026-11-14")
        self.assertGreater(res["predicted_demand_kg"], 0)
        self.assertGreater(res["estimated_meals_needed"], 0)
        self.assertEqual(res["locality_id"], "LOC_01_GANDHINAGAR")

    def test_supply_prediction_physical_invariant(self):
        """Strict physical law: collected supply must NEVER exceed listed supply."""
        res = JivaharIntelligenceEngine.predict_supply("LOC_12_APMC_YARD", "2026-11-14")
        listed = res["predicted_listed_supply_kg"]
        collected = res["predicted_collected_supply_kg"]
        self.assertGreater(listed, 0)
        self.assertGreater(collected, 0)
        self.assertLessEqual(collected, listed)

    def test_forecast_surplus_and_deficit_detection(self):
        """APMC Yard should be a SURPLUS hub, while Millerpet/Cowl Bazaar have DEFICITs."""
        apmc = JivaharIntelligenceEngine.forecast_locality("LOC_12_APMC_YARD", "2026-11-14")
        self.assertEqual(apmc["status"], "SURPLUS")
        self.assertGreater(apmc["net_balance_kg"], 0)

        cowl = JivaharIntelligenceEngine.forecast_locality("LOC_02_COWL_BAZAAR", "2026-11-14")
        self.assertEqual(cowl["status"], "DEFICIT")
        self.assertLess(cowl["net_balance_kg"], 0)

    def test_city_overview_and_redistribution_routes(self):
        """City overview must compute aggregated metrics and pair surplus with deficit clusters."""
        overview = JivaharIntelligenceEngine.get_city_overview("2026-11-14")
        self.assertEqual(overview["total_localities"], 12)
        self.assertIn("metrics", overview)
        self.assertGreater(overview["metrics"]["total_demand_kg"], 0)
        self.assertGreater(overview["metrics"]["total_collected_supply_kg"], 0)
        self.assertIn(overview["metrics"]["city_status"], ["SURPLUS", "DEFICIT"])

        # Redistribution routing check
        routes = overview["redistribution_routes"]
        self.assertGreater(len(routes), 0)
        for r in routes:
            self.assertIn("source_name", r)
            self.assertIn("target_name", r)
            self.assertGreater(r["transfer_kg"], 0)
            self.assertGreater(r["distance_km"], 0)
            self.assertGreater(r["meals_rescued"], 0)
            self.assertTrue(len(r["instruction"]) > 10)

    def test_scenario_simulation(self):
        """Scaling active donors by 1.5x should increase collected supply."""
        sim = JivaharIntelligenceEngine.simulate_scenario("LOC_02_COWL_BAZAAR", "2026-11-14", donor_scale=1.5)
        self.assertGreaterEqual(
            sim["simulated"]["predicted_collected_supply_kg"],
            sim["baseline"]["predicted_collected_supply_kg"]
        )
        self.assertGreater(sim["impact"]["delta_balance_kg"], 0)

    def test_model_metadata(self):
        """Model metadata must expose R2 metrics and model names."""
        meta = JivaharIntelligenceEngine.get_model_metadata()
        self.assertIn("selected_models", meta)
        self.assertIn("demand_prediction", meta["selected_models"])
        perf = meta["selected_models"]["demand_prediction"]["test_performance"]
        self.assertGreaterEqual(perf["r2_score"], 0.95)


class TestIntelligenceFlaskEndpoints(unittest.TestCase):

    def setUp(self):
        import app as flask_app_module
        self.app = flask_app_module.app
        self.app.testing = True
        self.client = self.app.test_client()

    def test_api_localities(self):
        res = self.client.get('/api/intelligence/localities')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["total"], 12)

    def test_api_model_info(self):
        res = self.client.get('/api/intelligence/model-info')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("model_metadata", data)

    def test_api_demand(self):
        res = self.client.post('/api/intelligence/demand', json={
            "area_id": "LOC_01_GANDHINAGAR",
            "date": "2026-11-14"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertGreater(data["prediction"]["predicted_demand_kg"], 0)

    def test_api_demand_missing_area_id(self):
        res = self.client.post('/api/intelligence/demand', json={})
        self.assertEqual(res.status_code, 400)

    def test_api_supply(self):
        res = self.client.post('/api/intelligence/supply', json={
            "area_id": "LOC_01_GANDHINAGAR",
            "date": "2026-11-14"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertLessEqual(
            data["prediction"]["predicted_collected_supply_kg"],
            data["prediction"]["predicted_listed_supply_kg"]
        )

    def test_api_forecast(self):
        res = self.client.post('/api/intelligence/forecast', json={
            "area_id": "LOC_02_COWL_BAZAAR",
            "date": "2026-11-14"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn(data["forecast"]["status"], ["SURPLUS", "DEFICIT"])

    def test_api_city_overview(self):
        res = self.client.get('/api/intelligence/city-overview?date=2026-11-14')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("city_overview", data)
        self.assertEqual(len(data["city_overview"]["localities"]), 12)

    def test_api_simulate(self):
        res = self.client.post('/api/intelligence/simulate', json={
            "area_id": "LOC_02_COWL_BAZAAR",
            "date": "2026-11-14",
            "donor_scale": 1.4
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("impact", data["simulation"])

    def test_api_locality_alert(self):
        res = self.client.get('/api/intelligence/locality-alert?locality=Cowl%20Bazaar')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["locality"]["name"], "Cowl Bazaar")


if __name__ == '__main__':
    unittest.main()

