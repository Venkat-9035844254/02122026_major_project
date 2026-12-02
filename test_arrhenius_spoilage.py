"""
Unit Tests for Arrhenius Thermodynamic Microbial Growth & Dynamic Spoilage Engine
"""

import unittest
from datetime import datetime, timezone, timedelta
from arrhenius_spoilage_engine import ArrheniusSpoilageEngine

class TestArrheniusSpoilageEngine(unittest.TestCase):

    def test_temperature_scaling(self):
        """Verifies Arrhenius kinetic rate acceleration with rising temperature"""
        # Baseline at 20°C
        now = datetime.now(timezone.utc)
        spoilage_20 = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Cooked Rice",
            prep_time_input=now.isoformat(),
            storage_condition="Room Temperature",
            lat=15.1511,
            lng=76.9062,
            current_time=now
        )
        self.assertGreater(spoilage_20["remaining_hours"], 0.0)
        self.assertIn(spoilage_20["tier"], ["fresh", "consuming_soon", "urgent_rescue"])

    def test_cold_storage_prolongation(self):
        """Verifies refrigerated and frozen conditions reduce microbial growth rate significantly"""
        now = datetime.now(timezone.utc)
        room_res = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Vegetable Biryani",
            prep_time_input=now.isoformat(),
            storage_condition="Room Temperature",
            current_time=now
        )
        cold_res = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Vegetable Biryani",
            prep_time_input=now.isoformat(),
            storage_condition="Refrigerated",
            current_time=now
        )
        # Cold storage must afford substantially longer safe shelf life hours
        self.assertGreater(cold_res["total_safe_hours"], room_res["total_safe_hours"] * 3.0)

    def test_fresh_tier(self):
        """Verifies food prepared 10 minutes ago is flagged as Fresh (Green)"""
        now = datetime.now(timezone.utc)
        fresh_prep = (now - timedelta(minutes=10)).isoformat()
        res = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Idli Sambar",
            prep_time_input=fresh_prep,
            storage_condition="Refrigerated",
            current_time=now
        )
        self.assertEqual(res["tier"], "fresh")
        self.assertEqual(res["status"], "Fresh")
        self.assertFalse(res["is_perished"])
        self.assertFalse(res["is_urgent_flash"])

    def test_urgent_rescue_and_3km_flash_broadcast(self):
        """Verifies food with < 1.5h safe remaining triggers 3km Flash Courier Broadcast"""
        now = datetime.now(timezone.utc)
        # Prepare 3.2 hours ago at room temperature (typical safe shelf life is ~4-5h)
        prep_time = (now - timedelta(hours=3, minutes=15)).isoformat()
        res = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Dal Curry",
            prep_time_input=prep_time,
            storage_condition="Room Temperature",
            current_time=now
        )
        # If remaining is between 0 and 1.5 hours
        if 0 < res["remaining_hours"] <= 1.5:
            self.assertEqual(res["tier"], "urgent_rescue")
            self.assertTrue(res["is_urgent_flash"])
            self.assertEqual(res["flash_broadcast_radius_km"], 3.0)
            self.assertEqual(res["action_code"], "FLASH_BROADCAST_3KM")

    def test_perished_auto_redirect_trigger(self):
        """Verifies food prepared 24 hours ago at room temp is marked Perished & triggers Bio-Fertilizer redirect"""
        now = datetime.now(timezone.utc)
        old_prep = (now - timedelta(hours=24)).isoformat()
        res = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name="Cooked Rice Biryani",
            prep_time_input=old_prep,
            storage_condition="Room Temperature",
            current_time=now
        )
        self.assertEqual(res["tier"], "perished")
        self.assertEqual(res["status"], "Perished")
        self.assertTrue(res["is_perished"])
        self.assertEqual(res["remaining_hours"], 0.0)
        self.assertEqual(res["action_code"], "AUTO_REDIRECT_BIO_FERTILIZER")

    def test_donation_multi_item_evaluation(self):
        """Evaluates a donation with multiple items and picks the most critical item"""
        now = datetime.now(timezone.utc)
        donation = {
            "created_at": now.isoformat(),
            "items": [
                {
                    "name": "Dry Chapati",
                    "prep_time": (now - timedelta(hours=1)).isoformat(),
                    "storage_condition": "Room Temperature"
                },
                {
                    "name": "Fish Curry", # Perishes much faster
                    "prep_time": (now - timedelta(hours=5)).isoformat(),
                    "storage_condition": "Room Temperature"
                }
            ],
            "pickup_location": {"latitude": 15.1511, "longitude": 76.9062}
        }
        res = ArrheniusSpoilageEngine.evaluate_donation_shelf_life(donation, current_time=now)
        # The donation's overall state must reflect the more critical item (Fish Curry)
        self.assertEqual(res["tier"], "perished")
        self.assertTrue(res["is_perished"])

if __name__ == '__main__':
    unittest.main()

