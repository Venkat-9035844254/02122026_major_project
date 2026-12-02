"""
Unit and Integration Tests for Bayesian Trust Engine & Feedback System
"""
import unittest
import json
from datetime import datetime, timezone, timedelta
from bayesian_trust_engine import BayesianTrustEngine
from bson import ObjectId


class TestBayesianTrustEngineMath(unittest.TestCase):

    def test_new_user_neutral_baseline(self):
        """Brand-new user with 0 completed, 0 reviews, 0 penalties starts at ~83.3 neutral baseline."""
        res = BayesianTrustEngine.calculate_raw_score(
            completed_count=0,
            cancelled_count=0,
            penalties_count=0,
            ratings_list=[],
            account_age_days=0.0
        )
        self.assertAlmostEqual(res["trust_score"], 83.3, delta=0.5)
        self.assertEqual(res["tier_key"], "trusted")
        self.assertEqual(res["tier_label"], "Trusted Community Member")

    def test_platinum_tier_high_reputation(self):
        """Active donor with 15 completions, all 5-star ratings, mature account achieves Platinum."""
        res = BayesianTrustEngine.calculate_raw_score(
            completed_count=15,
            cancelled_count=0,
            penalties_count=0,
            ratings_list=[5.0, 5.0, 5.0, 4.8, 5.0, 5.0],
            account_age_days=60.0
        )
        self.assertGreaterEqual(res["trust_score"], 90.0)
        self.assertEqual(res["tier_key"], "platinum")
        self.assertEqual(res["tier_label"], "Platinum Verified Partner")

    def test_cancellation_and_penalty_deterioration(self):
        """User with frequent cancellations and penalties drops into Under Review / High Risk (<50)."""
        res = BayesianTrustEngine.calculate_raw_score(
            completed_count=2,
            cancelled_count=6,
            penalties_count=3,
            ratings_list=[2.0, 1.0],
            account_age_days=40.0
        )
        self.assertLess(res["trust_score"], 50.0)
        self.assertEqual(res["tier_key"], "high_risk")
        self.assertEqual(res["tier_label"], "Under Review / High Risk")

    def test_standard_tier_intermediate(self):
        """User with modest rating / some cancellations sits in Standard Member (50 - 74.9)."""
        res = BayesianTrustEngine.calculate_raw_score(
            completed_count=3,
            cancelled_count=3,
            penalties_count=1,
            ratings_list=[3.0, 3.5],
            account_age_days=30.0
        )
        self.assertGreaterEqual(res["trust_score"], 50.0)
        self.assertLess(res["trust_score"], 75.0)
        self.assertEqual(res["tier_key"], "standard")

    def test_bounds_strict(self):
        """Score must never exceed 100.0 or go below 0.0."""
        res_max = BayesianTrustEngine.calculate_raw_score(100, 0, 0, [5.0]*50, 100)
        self.assertLessEqual(res_max["trust_score"], 100.0)

        res_min = BayesianTrustEngine.calculate_raw_score(0, 50, 20, [1.0]*10, 0)
        self.assertGreaterEqual(res_min["trust_score"], 0.0)

    def test_account_age_weighting(self):
        """Immature accounts (e.g. 3 days old) have positive evidence dampened by W_age."""
        new_res = BayesianTrustEngine.calculate_raw_score(5, 0, 0, [5.0, 5.0], account_age_days=3.0)
        mature_res = BayesianTrustEngine.calculate_raw_score(5, 0, 0, [5.0, 5.0], account_age_days=30.0)
        self.assertLess(new_res["trust_score"], mature_res["trust_score"])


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
                target[k] = v
        if "$push" in update:
            for k, v in update["$push"].items():
                if k not in target or not isinstance(target[k], list):
                    target[k] = []
                target[k].append(v)
        if "$inc" in update:
            for k, v in update["$inc"].items():
                target[k] = target.get(k, 0) + v

        class MockMod:
            modified_count = 1
            matched_count = 1
        return MockMod()


class TestFeedbackRESTApi(unittest.TestCase):

    def setUp(self):
        import app as flask_app_module
        self.app_mod = flask_app_module
        
        # Patch collections with MockCollection
        self.mock_users = MockCollection()
        self.mock_donations = MockCollection()
        self.mock_feedbacks = MockCollection()
        self.mock_audit = MockCollection()

        self.app_mod.users_collection = self.mock_users
        self.app_mod.donations_collection = self.mock_donations
        self.app_mod.feedbacks_collection = self.mock_feedbacks
        self.app_mod.admin_audit_logs = self.mock_audit
        
        # Mock db dict access
        mock_db = {
            'users': self.mock_users,
            'donations': self.mock_donations,
            'feedbacks': self.mock_feedbacks,
            'admin_audit_logs': self.mock_audit,
            'manufacturer_orders': MockCollection()
        }
        self.app_mod.db = mock_db

        self.app_mod.app.config['TESTING'] = True
        self.client = self.app_mod.app.test_client()

        # Seed test donor user
        self.donor_id = "507f1f77bcf86cd799439011"
        self.mock_users.insert_one({
            "_id": ObjectId(self.donor_id),
            "name": "Organic Kitchen Ballari",
            "email": "kitchen@jivahar.org",
            "role": "donor",
            "created_at": (datetime.now(timezone.utc) - timedelta(days=45)).isoformat()
        })

        # Seed test completed donation
        self.deliv_donation_id = "507f1f77bcf86cd799439022"
        self.mock_donations.insert_one({
            "_id": ObjectId(self.deliv_donation_id),
            "donor_id": self.donor_id,
            "status": "Delivered",
            "assignment_status": "Completed & Delivered",
            "assigned_ngo": {"id": "ngo_99", "name": "Abhaya Shelter"},
            "volunteer": "Ramesh Volunteer",
            "items": [{"name": "Veg Meals", "quantity": 30, "unit": "plates"}]
        })

        # Seed test pending donation (not completed)
        self.pending_donation_id = "507f1f77bcf86cd799439033"
        self.mock_donations.insert_one({
            "_id": ObjectId(self.pending_donation_id),
            "donor_id": self.donor_id,
            "status": "Pending",
            "assignment_status": "Waiting for Pickup"
        })

    def test_feedback_rejected_for_non_terminal_donation(self):
        """Feedback submitted for non-delivered donation must return 400 Bad Request."""
        res = self.client.post(f"/api/transactions/{self.pending_donation_id}/feedback", json={
            "rating": 5,
            "quality_rating": 5,
            "packaging_rating": 4,
            "punctuality_rating": 5,
            "feedback_text": "Premature review",
            "author_role": "recipient"
        })
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertFalse(data["success"])
        self.assertIn("terminal state", data["message"])

    def test_feedback_submission_success_and_trust_update(self):
        """Recipient submits 5-star feedback on completed donation; returns 201 and updates trust score."""
        res = self.client.post(f"/api/transactions/{self.deliv_donation_id}/feedback", json={
            "rating": 5,
            "quality_rating": 5,
            "packaging_rating": 4,
            "punctuality_rating": 5,
            "feedback_text": "Food was fresh, warm, and exceptionally packed!",
            "author_role": "recipient",
            "author_name": "Abhaya Shelter Admin"
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertIn("trust_score", data)
        self.assertIn("trust_badge", data)
        self.assertGreaterEqual(data["trust_score"], 80.0)

        # Verify parent transaction was updated
        parent = self.mock_donations.find_one({"_id": ObjectId(self.deliv_donation_id)})
        self.assertTrue(parent.get("has_feedback_from_recipient"))
        self.assertTrue(len(parent.get("feedbacks", [])) > 0)

    def test_duplicate_submission_prevention(self):
        """Submitting feedback twice for the same role on the same transaction must return 409 Conflict."""
        # 1st submission
        self.client.post(f"/api/transactions/{self.deliv_donation_id}/feedback", json={
            "rating": 5,
            "author_role": "recipient",
            "author_name": "Abhaya Shelter"
        })

        # 2nd duplicate submission
        res_dup = self.client.post(f"/api/transactions/{self.deliv_donation_id}/feedback", json={
            "rating": 4,
            "author_role": "recipient",
            "author_name": "Abhaya Shelter"
        })
        self.assertEqual(res_dup.status_code, 409)
        data = res_dup.get_json()
        self.assertFalse(data["success"])

    def test_multi_role_feedback_from_courier(self):
        """Courier/volunteer can also submit review for the same completed transaction."""
        # Recipient submits
        res1 = self.client.post(f"/api/transactions/{self.deliv_donation_id}/feedback", json={
            "rating": 5,
            "author_role": "recipient"
        })
        self.assertEqual(res1.status_code, 201)

        # Courier submits review
        res2 = self.client.post(f"/api/transactions/{self.deliv_donation_id}/feedback", json={
            "rating": 5,
            "quality_rating": 5,
            "packaging_rating": 5,
            "punctuality_rating": 5,
            "feedback_text": "Handover was prompt and packaging was spill-proof.",
            "author_role": "courier",
            "author_name": "Ramesh Courier"
        })
        self.assertEqual(res2.status_code, 201)

        # Check transaction status endpoint
        res_status = self.client.get(f"/api/transactions/{self.deliv_donation_id}/feedback")
        data_status = res_status.get_json()
        self.assertTrue(data_status["has_feedback_from_recipient"])
        self.assertTrue(data_status["has_feedback_from_courier"])
        self.assertEqual(len(data_status["feedbacks"]), 2)

    def test_get_user_feedbacks_and_aggregates(self):
        """GET /api/users/:id/feedbacks returns reviews, star averages, and Bayesian Trust data."""
        # Insert 2 reviews
        self.mock_feedbacks.insert_one({
            "target_user_id": self.donor_id,
            "rating": 5.0,
            "quality_rating": 5.0,
            "packaging_rating": 4.0,
            "punctuality_rating": 5.0,
            "author_role": "recipient",
            "author_name": "Reviewer 1",
            "feedback_text": "Excellent",
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        self.mock_feedbacks.insert_one({
            "target_user_id": self.donor_id,
            "rating": 4.0,
            "quality_rating": 4.0,
            "packaging_rating": 4.0,
            "punctuality_rating": 4.0,
            "author_role": "courier",
            "author_name": "Reviewer 2",
            "feedback_text": "Good punctuality",
            "created_at": datetime.now(timezone.utc).isoformat()
        })

        res = self.client.get(f"/api/users/{self.donor_id}/feedbacks")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(len(data["feedbacks"]), 2)
        self.assertEqual(data["aggregates"]["average_rating"], 4.5)
        self.assertEqual(data["aggregates"]["packaging_average"], 4.0)
        self.assertIn("trust", data)
        self.assertIn("tier_label", data["trust"])

    def test_admin_feedbacks_endpoint(self):
        """GET /api/admin/feedbacks allows filtering by role, rating, and searching."""
        self.mock_feedbacks.insert_one({
            "target_user_id": self.donor_id,
            "rating": 5.0,
            "author_role": "recipient",
            "author_name": "NGO Spark",
            "feedback_text": "Delicious meals delivered",
            "created_at": "2026-11-10T10:00:00Z"
        })
        self.mock_feedbacks.insert_one({
            "target_user_id": self.donor_id,
            "rating": 2.0,
            "author_role": "courier",
            "author_name": "Rider Raj",
            "feedback_text": "Donor was late by 45 minutes",
            "created_at": "2026-11-10T11:00:00Z"
        })

        # Test filter by role
        res_role = self.client.get("/api/admin/feedbacks?role=courier")
        data_role = res_role.get_json()
        self.assertEqual(res_role.status_code, 200)
        self.assertEqual(len(data_role["feedbacks"]), 1)
        self.assertEqual(data_role["feedbacks"][0]["author_name"], "Rider Raj")

        # Test search
        res_search = self.client.get("/api/admin/feedbacks?search=Delicious")
        data_search = res_search.get_json()
        self.assertEqual(len(data_search["feedbacks"]), 1)
        self.assertEqual(data_search["feedbacks"][0]["author_name"], "NGO Spark")


if __name__ == '__main__':
    unittest.main()
