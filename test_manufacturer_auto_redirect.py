"""
Integration and Unit Tests for Nearest Fertilizer Manufacturer Notification & Redirection
"""
import unittest
import json
from datetime import datetime, timezone, timedelta
from bson import ObjectId

# Import Flask app and mock collections
import app as flask_module
from app import app, redirect_donation_to_manufacturer, evaluate_cascade_status, find_nearest_manufacturer


class MockCursor:
    def __init__(self, data):
        self._data = list(data)

    def sort(self, key, direction=-1):
        reverse = (direction == -1)
        self._data.sort(key=lambda x: x.get(key, ""), reverse=reverse)
        return self

    def skip(self, n):
        self._data = self._data[n:]
        return self

    def limit(self, n):
        self._data = self._data[:n]
        return self

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class MockCollection:
    def __init__(self):
        self.docs = []

    def _match(self, doc, query):
        if not query:
            return True
        for k, v in query.items():
            if k == "$or":
                if not any(self._match(doc, subq) for subq in v):
                    return False
                continue
            if k == "_id":
                doc_id = str(doc.get('_id'))
                if isinstance(v, dict) and "$in" in v:
                    in_vals = [str(x) for x in v["$in"]]
                    if doc_id not in in_vals:
                        return False
                elif doc_id != str(v):
                    return False
                continue
            if isinstance(v, dict):
                val = doc.get(k)
                if "$in" in v:
                    in_vals = [str(x) for x in v["$in"]]
                    if str(val) not in in_vals:
                        return False
                elif "$ne" in v:
                    if str(val) == str(v["$ne"]):
                        return False
                elif "$exists" in v:
                    exists_bool = (k in doc)
                    if exists_bool != v["$exists"]:
                        return False
                elif "$regex" in v:
                    import re
                    pattern = v["$regex"]
                    opts = re.IGNORECASE if v.get("$options") == "i" else 0
                    if not re.search(pattern, str(val or ''), opts):
                        return False
                elif "$gte" in v or "$lt" in v:
                    val_num = float(val or 0)
                    if "$gte" in v and val_num < v["$gte"]:
                        return False
                    if "$lt" in v and val_num >= v["$lt"]:
                        return False
            else:
                if str(doc.get(k)) != str(v):
                    return False
        return True

    def find_one(self, query=None):
        for doc in self.docs:
            if self._match(doc, query):
                return dict(doc)
        return None

    def find(self, query=None, projection=None):
        matched = [dict(doc) for doc in self.docs if self._match(doc, query)]
        return MockCursor(matched)

    def count_documents(self, query=None):
        return sum(1 for doc in self.docs if self._match(doc, query))

    def insert_one(self, doc):
        d = dict(doc)
        if '_id' not in d:
            d['_id'] = ObjectId()
        self.docs.append(d)
        class InsertResult:
            def __init__(self, ins_id):
                self.inserted_id = ins_id
        return InsertResult(d['_id'])

    def update_one(self, query, update):
        target = None
        for doc in self.docs:
            if self._match(doc, query):
                target = doc
                break
        if not target:
            class MockMod:
                modified_count = 0
                matched_count = 0
            return MockMod()

        if "$set" in update:
            for k, v in update["$set"].items():
                parts = k.split('.')
                curr = target
                for p in parts[:-1]:
                    if p not in curr or not isinstance(curr[p], dict):
                        curr[p] = {}
                    curr = curr[p]
                curr[parts[-1]] = v
        if "$push" in update:
            for k, v in update["$push"].items():
                if k not in target or not isinstance(target[k], list):
                    target[k] = []
                target[k].append(v)

        class MockMod:
            modified_count = 1
            matched_count = 1
        return MockMod()

    def update_many(self, query, update):
        count = 0
        for doc in self.docs:
            if self._match(doc, query):
                if "$set" in update:
                    for k, v in update["$set"].items():
                        parts = k.split('.')
                        curr = doc
                        for p in parts[:-1]:
                            if p not in curr or not isinstance(curr[p], dict):
                                curr[p] = {}
                            curr = curr[p]
                        curr[parts[-1]] = v
                count += 1
        class MockMod:
            modified_count = count
        return MockMod()


class TestManufacturerAutoRedirect(unittest.TestCase):

    def setUp(self):
        self.mock_donations = MockCollection()
        self.mock_users = MockCollection()
        self.mock_waste_intakes = MockCollection()
        self.mock_mfg_notifs = MockCollection()
        self.mock_audit = MockCollection()

        # Patch Flask app module collections
        flask_module.donations_collection = self.mock_donations
        flask_module.users_collection = self.mock_users
        flask_module.waste_intake_col = self.mock_waste_intakes
        flask_module.mfg_notifications_col = self.mock_mfg_notifs
        flask_module.admin_audit_logs = self.mock_audit

        self.client = app.test_client()

        # Seed 2 approved NGOs
        self.ngo1_id = ObjectId()
        self.ngo2_id = ObjectId()
        self.mock_users.insert_one({
            "_id": self.ngo1_id,
            "name": "Helping Hands Foundation",
            "email": "ngo1@help.org",
            "phone": "+91 98765 11111",
            "role": "ngo",
            "approved": True,
            "lat": 15.152,
            "lng": 76.907
        })
        self.mock_users.insert_one({
            "_id": self.ngo2_id,
            "name": "Food Relief Network",
            "email": "ngo2@relief.org",
            "phone": "+91 98765 22222",
            "role": "ngo",
            "approved": True,
            "lat": 15.160,
            "lng": 76.915
        })

        # Seed 2 registered Fertilizer Manufacturers (One close, one far)
        # Donor is at 15.1511, 76.9062
        self.mfg_near_id = ObjectId()
        self.mfg_far_id = ObjectId()

        self.mock_users.insert_one({
            "_id": self.mfg_near_id,
            "name": "EcoBio Fertilizer Works",
            "email": "ecobio@jivahar.com",
            "phone": "+91 98450 77777",
            "role": "manufacturer",
            "address": "Sector 3, Industrial Area, Bengaluru",
            "lat": 15.1550,
            "lng": 76.9100,
            "approved": True
        })

        self.mock_users.insert_one({
            "_id": self.mfg_far_id,
            "name": "Apex Agro Composting Ltd",
            "email": "apex@jivahar.com",
            "phone": "+91 98450 99999",
            "role": "manufacturer",
            "address": "Highway 7, Outer Agro Belt",
            "lat": 15.2500,
            "lng": 76.9900,
            "approved": True
        })

        # Seed a sample donor donation
        self.donation_id = ObjectId()
        self.mock_donations.insert_one({
            "_id": self.donation_id,
            "donor_id": "donor_001",
            "donor_name": "Royal Feast Catering",
            "status": "Pending",
            "items": [
                {"name": "Vegetable Biryani", "quantity": 18.5, "unit": "kg", "edibility": {"is_edible": True}}
            ],
            "pickup_location": {
                "address": "45 Palace Cross Rd, Bengaluru",
                "latitude": 15.1511,
                "longitude": 76.9062,
                "contact_name": "Chef Anand",
                "contact_phone": "+91 98450 12345"
            },
            "notification_cascade": {
                "active_tier": 1,
                "active_radius": "15 km",
                "ordered_ngos": [
                    {"id": str(self.ngo1_id), "name": "Helping Hands Foundation", "distance_km": 1.2},
                    {"id": str(self.ngo2_id), "name": "Food Relief Network", "distance_km": 3.4}
                ],
                "currently_notified": [
                    {"id": str(self.ngo1_id), "name": "Helping Hands Foundation", "distance_km": 1.2}
                ],
                "history": []
            },
            "rejected_by": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        })

    def test_find_nearest_manufacturer_algorithm(self):
        """Verify find_nearest_manufacturer accurately selects the closest plant and sorts by proximity"""
        nearest_mfg, ordered_mfgs = find_nearest_manufacturer(15.1511, 76.9062)
        self.assertIsNotNone(nearest_mfg)
        self.assertEqual(nearest_mfg["id"], str(self.mfg_near_id))
        self.assertEqual(nearest_mfg["name"], "EcoBio Fertilizer Works")
        self.assertLess(nearest_mfg["distance_km"], 2.0)
        self.assertEqual(len(ordered_mfgs), 2)
        self.assertLess(ordered_mfgs[0]["distance_km"], ordered_mfgs[1]["distance_km"])
        self.assertEqual(ordered_mfgs[1]["id"], str(self.mfg_far_id))

    def test_helper_redirect_donation_to_nearest_manufacturer(self):
        """Test redirect_donation_to_manufacturer targets the nearest fertilizer plant"""
        status = redirect_donation_to_manufacturer(self.donation_id, reason="Unit test direct route")
        self.assertEqual(status, "Directed to Manufacturer (All NGOs Passed)")

        # Verify donation updated with nearest manufacturer details
        updated_don = self.mock_donations.find_one({"_id": self.donation_id})
        self.assertEqual(updated_don["status"], "Directed to Manufacturer (All NGOs Passed)")
        self.assertTrue(updated_don["directed_to_manufacturer"])
        self.assertEqual(updated_don["notification_cascade"]["active_tier"], 3)
        self.assertIn("EcoBio Fertilizer Works", updated_don["notification_cascade"]["active_radius"])
        self.assertIsNotNone(updated_don.get("nearest_manufacturer"))
        self.assertEqual(updated_don["nearest_manufacturer"]["id"], str(self.mfg_near_id))

        # Verify waste_intakes collection has nearest manufacturer as target
        waste_entry = self.mock_waste_intakes.find_one({"donation_id": str(self.donation_id)})
        self.assertIsNotNone(waste_entry)
        self.assertEqual(waste_entry["status"], "Available")
        self.assertEqual(waste_entry["quantity_kg"], 18.5)
        self.assertEqual(waste_entry["target_manufacturer_id"], str(self.mfg_near_id))
        self.assertEqual(waste_entry["target_manufacturer_name"], "EcoBio Fertilizer Works")

        # Verify manufacturer_notifications collection targets nearest facility
        notif = self.mock_mfg_notifs.find_one({"donation_id": str(self.donation_id)})
        self.assertIsNotNone(notif)
        self.assertEqual(notif["priority"], "HIGH")
        self.assertEqual(notif["manufacturer_id"], str(self.mfg_near_id))
        self.assertFalse(notif["read"])
        self.assertIn("Chef Anand", notif["message"])
        self.assertIn("EcoBio Fertilizer Works", notif["message"])

    def test_donor_create_non_edible_notifies_nearest_manufacturer(self):
        """When donor creates a donation with inedible food, nearest fertilizer manufacturer is notified directly"""
        payload = {
            "donor_id": "donor_999",
            "items": [
                {
                    "name": "Spoiled Milk & Curd",
                    "quantity": 30.0,
                    "unit": "kg",
                    "edibility": {"is_edible": False, "reason": "Soured past expiry date"}
                }
            ],
            "pickup_location": {
                "address": "77 Brigade Rd, Bengaluru",
                "latitude": 15.1511,
                "longitude": 76.9062,
                "contact_name": "Dairy Supplier",
                "contact_phone": "+91 99999 88888"
            }
        }

        resp = self.client.post(
            "/api/donations",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertTrue(data["has_non_edible"])

        # Check nearest manufacturer reported in summary
        summary = data["notification_summary"]
        self.assertTrue(summary["directed_to_manufacturer"])
        self.assertIsNotNone(summary["nearest_manufacturer"])
        self.assertEqual(summary["nearest_manufacturer"]["id"], str(self.mfg_near_id))
        self.assertEqual(summary["nearest_manufacturer"]["name"], "EcoBio Fertilizer Works")

        # Verify message mentions nearest facility
        self.assertIn("EcoBio Fertilizer Works", data["message"])

        # Verify notification created specifically for nearest manufacturer
        notif = self.mock_mfg_notifs.find_one({"manufacturer_id": str(self.mfg_near_id)})
        self.assertIsNotNone(notif)
        self.assertEqual(notif["quantity_kg"], 30.0)
        self.assertIn("Spoiled Milk", notif["message"])

    def test_sequential_ngo_rejection_then_auto_redirect_to_nearest_mfg(self):
        """
        Step 1: NGO 1 rejects -> donation routes sequentially to NGO 2 (not redirected yet).
        Step 2: NGO 2 rejects -> all registered NGOs exhausted -> automatically redirected to nearest manufacturer.
        """
        # Step 1: NGO 1 rejects
        resp1 = self.client.post(
            f"/api/donations/reject/{str(self.donation_id)}",
            data=json.dumps({"ngo_id": str(self.ngo1_id), "reason": "No volunteers available today"}),
            content_type="application/json"
        )
        self.assertEqual(resp1.status_code, 200)
        data1 = json.loads(resp1.data)
        self.assertTrue(data1["success"])
        self.assertFalse(data1.get("redirected_to_manufacturer", False))
        self.assertIsNotNone(data1.get("next_ngo"))
        self.assertEqual(data1["next_ngo"]["id"], str(self.ngo2_id))

        # Check donation still in Pending state
        don1 = self.mock_donations.find_one({"_id": self.donation_id})
        self.assertEqual(don1.get("status", "Pending"), "Pending")
        self.assertIn(str(self.ngo1_id), don1["rejected_by"])

        # Step 2: NGO 2 rejects (the last registered NGO)
        resp2 = self.client.post(
            f"/api/donations/reject/{str(self.donation_id)}",
            data=json.dumps({"ngo_id": str(self.ngo2_id), "reason": "Capacity full"}),
            content_type="application/json"
        )
        self.assertEqual(resp2.status_code, 200)
        data2 = json.loads(resp2.data)
        self.assertTrue(data2["success"])
        self.assertTrue(data2.get("redirected_to_manufacturer"))
        self.assertIsNone(data2.get("next_ngo"))
        self.assertEqual(data2.get("status"), "Directed to Manufacturer (All NGOs Passed)")
        self.assertIsNotNone(data2.get("nearest_manufacturer"))
        self.assertEqual(data2["nearest_manufacturer"]["id"], str(self.mfg_near_id))

        # Verify parent donation status and assigned manufacturer
        don2 = self.mock_donations.find_one({"_id": self.donation_id})
        self.assertEqual(don2["status"], "Directed to Manufacturer (All NGOs Passed)")
        self.assertTrue(don2["directed_to_manufacturer"])
        self.assertEqual(don2["notification_cascade"]["active_tier"], 3)
        self.assertEqual(don2["nearest_manufacturer"]["id"], str(self.mfg_near_id))

        # Verify waste inflow created
        waste = self.mock_waste_intakes.find_one({"donation_id": str(self.donation_id)})
        self.assertIsNotNone(waste)
        self.assertEqual(waste["status"], "Available")
        self.assertEqual(waste["target_manufacturer_id"], str(self.mfg_near_id))

        # Verify notification created for nearest facility
        mfg_notif = self.mock_mfg_notifs.find_one({"donation_id": str(self.donation_id)})
        self.assertIsNotNone(mfg_notif)
        self.assertEqual(mfg_notif["priority"], "HIGH")
        self.assertEqual(mfg_notif["manufacturer_id"], str(self.mfg_near_id))

    def test_get_registered_manufacturers_proximity_api(self):
        """GET /api/manufacturers with lat/lng returns facilities sorted ascending by proximity distance"""
        resp = self.client.get("/api/manufacturers?lat=15.1511&lng=76.9062")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertEqual(len(data["manufacturers"]), 2)

        # Nearest must be EcoBio
        self.assertEqual(data["nearest_manufacturer"]["id"], str(self.mfg_near_id))
        self.assertEqual(data["manufacturers"][0]["id"], str(self.mfg_near_id))
        self.assertEqual(data["manufacturers"][1]["id"], str(self.mfg_far_id))
        self.assertLess(data["manufacturers"][0]["distance_km"], data["manufacturers"][1]["distance_km"])

    def test_manufacturer_notifications_filtered_by_id(self):
        """GET /api/manufacturer/notifications?manufacturer_id=... returns notifications targeted to that facility"""
        # Trigger redirect to generate notification for mfg_near
        redirect_donation_to_manufacturer(self.donation_id, reason="Filter test")

        # Query notifications for mfg_near
        resp = self.client.get(f"/api/manufacturer/notifications?manufacturer_id={str(self.mfg_near_id)}")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertGreaterEqual(len(data["notifications"]), 1)
        self.assertEqual(data["notifications"][0]["manufacturer_id"], str(self.mfg_near_id))

    def test_evaluate_cascade_status_all_ngos_rejected(self):
        """evaluate_cascade_status automatically routes to manufacturer if rejected_by contains all registered NGOs"""
        don_id = ObjectId()
        don_doc = {
            "_id": don_id,
            "status": "Pending",
            "items": [{"name": "Curry Rice", "quantity": 10.0, "unit": "kg"}],
            "pickup_location": {"address": "South Zone", "latitude": 15.1511, "longitude": 76.9062},
            "rejected_by": [str(self.ngo1_id), str(self.ngo2_id)],
            "notification_cascade": {
                "active_tier": 1,
                "history": []
            },
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        self.mock_donations.insert_one(don_doc)

        eval_result = evaluate_cascade_status(don_doc)
        self.assertEqual(eval_result["status"], "Directed to Manufacturer (All NGOs Passed)")
        self.assertTrue(eval_result["directed_to_manufacturer"])

        # Check DB reflects this
        persisted = self.mock_donations.find_one({"_id": don_id})
        self.assertEqual(persisted["status"], "Directed to Manufacturer (All NGOs Passed)")
        self.assertEqual(persisted["nearest_manufacturer"]["id"], str(self.mfg_near_id))

    def test_evaluate_cascade_status_time_expiry_routes_to_manufacturer(self):
        """Donation unclaimed for >= 30 minutes automatically transitions to Manufacturer (Tier 3)"""
        don_id = ObjectId()
        old_time = datetime.now(timezone.utc) - timedelta(minutes=35)
        don_doc = {
            "_id": don_id,
            "status": "Pending",
            "items": [{"name": "Leftover Bread & Buns", "quantity": 15.0, "unit": "kg"}],
            "pickup_location": {"address": "North Sector", "latitude": 15.1511, "longitude": 76.9062},
            "rejected_by": [],
            "notification_cascade": {
                "active_tier": 2,
                "history": []
            },
            "created_at": old_time.isoformat()
        }
        self.mock_donations.insert_one(don_doc)

        eval_result = evaluate_cascade_status(don_doc)
        self.assertEqual(eval_result["status"], "Directed to Manufacturer (All NGOs Passed)")
        self.assertTrue(eval_result["directed_to_manufacturer"])

    def test_advance_cascade_tier2_to_manufacturer(self):
        """Advancing cascade when already at Tier 2 moves to Tier 3 (Manufacturer Redirection)"""
        don_id = ObjectId()
        don_doc = {
            "_id": don_id,
            "status": "Pending",
            "items": [{"name": "Mixed Produce", "quantity": 25.0, "unit": "kg"}],
            "pickup_location": {"address": "East Market", "latitude": 15.1511, "longitude": 76.9062},
            "notification_cascade": {
                "active_tier": 2,
                "active_radius": "25 km",
                "history": []
            }
        }
        self.mock_donations.insert_one(don_doc)

        resp = self.client.post(f"/api/donations/cascade-advance/{str(don_id)}")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertEqual(data["active_tier"], 3)
        self.assertTrue(data["directed_to_manufacturer"])

        # Check subsequent attempt returns 400
        resp_again = self.client.post(f"/api/donations/cascade-advance/{str(don_id)}")
        self.assertEqual(resp_again.status_code, 400)


if __name__ == '__main__':
    unittest.main()
