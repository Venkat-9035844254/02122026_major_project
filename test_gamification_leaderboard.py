"""
Unit & Integration Tests for Gamification & Community Hero Leaderboards
"""
import unittest
from bson import ObjectId
from gamification_engine import GamificationEngine


class MockCollection:
    def __init__(self, initial_docs=None):
        self.docs = list(initial_docs or [])

    def find_one(self, query=None):
        res = self.find(query)
        return res[0] if res else None

    def find(self, query=None):
        if not query:
            return [dict(d) for d in self.docs]
        matched = []
        for d in self.docs:
            if self._matches(d, query):
                matched.append(dict(d))
        return matched

    def _matches(self, doc, query):
        for k, v in query.items():
            if k == "$or":
                if not any(self._matches(doc, q) for q in v):
                    return False
                continue
            if k == "_id":
                if str(doc.get("_id")) != str(v):
                    return False
                continue
            if isinstance(v, dict) and "$regex" in v:
                import re
                val = str(doc.get(k, ""))
                flags = re.IGNORECASE if "i" in v.get("$options", "") else 0
                if not re.search(v["$regex"], val, flags):
                    return False
                continue
            if doc.get(k) != v:
                return False
        return True

    def count_documents(self, query=None):
        return len(self.find(query))

    def insert_one(self, doc):
        d = dict(doc)
        if "_id" not in d:
            d["_id"] = ObjectId()
        self.docs.append(d)
        class Res:
            inserted_id = d["_id"]
        return Res()

    def update_one(self, query, update):
        target = self.find_one(query)
        if not target:
            return
        for d in self.docs:
            if str(d.get("_id")) == str(target.get("_id")):
                if "$set" in update:
                    d.update(update["$set"])
                break


class TestGamificationEngine(unittest.TestCase):

    def test_feedback_karma_perfect_review(self):
        """A 5-star review from an NGO with detailed qualitative text awards maximal karma points"""
        feedback = {
            "rating": 5.0,
            "quality_rating": 5.0,
            "packaging_rating": 5.0,
            "punctuality_rating": 5.0,
            "feedback_text": "Excellent piping hot food quality, perfectly packed and arrived right on schedule!",
            "author_role": "recipient"
        }
        points, breakdown = GamificationEngine.calculate_feedback_karma(feedback)
        
        # Base (25) + Rating (50) + Criteria (30) + Perfect (25) + Text (15) + Role (15) = 160
        self.assertEqual(points, 160)
        self.assertEqual(breakdown["base_points"], 25)
        self.assertEqual(breakdown["rating_points"], 50)
        self.assertEqual(breakdown["criteria_points"], 30)
        self.assertEqual(breakdown["perfect_bonus"], 25)
        self.assertEqual(breakdown["text_bonus"], 15)
        self.assertEqual(breakdown["role_bonus"], 15)

    def test_feedback_karma_courier_review(self):
        """A 4-star review from a courier awards proportional karma"""
        feedback = {
            "rating": 4.0,
            "quality_rating": 4.0,
            "packaging_rating": 4.0,
            "punctuality_rating": 4.0,
            "feedback_text": "Good handover",
            "author_role": "courier"
        }
        points, breakdown = GamificationEngine.calculate_feedback_karma(feedback)
        
        # Base (25) + Rating (40) + Criteria (15) + Perfect (0) + Text (15) + Role (10) = 105
        self.assertEqual(points, 105)
        self.assertEqual(breakdown["role_bonus"], 10)
        self.assertEqual(breakdown["perfect_bonus"], 0)

    def test_tier_badge_assignment(self):
        """Verify tier badges for all meal thresholds"""
        # 0 meals -> Novice
        novice = GamificationEngine.get_tier_badge(0, 0)
        self.assertEqual(novice["id"], "novice_donor")

        # 1-50 meals -> Green Seedling
        seedling = GamificationEngine.get_tier_badge(25, 300)
        self.assertEqual(seedling["id"], "green_seedling")
        self.assertEqual(seedling["name"], "Green Seedling")
        self.assertEqual(seedling["medal"], "🥉")

        # 50-250 meals -> Community Protector
        protector = GamificationEngine.get_tier_badge(120, 1500)
        self.assertEqual(protector["id"], "community_protector")
        self.assertEqual(protector["name"], "Community Protector")
        self.assertEqual(protector["medal"], "🥈")

        # 250-1000 meals -> Eco Champion
        champion = GamificationEngine.get_tier_badge(650, 7500)
        self.assertEqual(champion["id"], "eco_champion")
        self.assertEqual(champion["name"], "Eco Champion")
        self.assertEqual(champion["medal"], "🥇")

        # 1000+ meals -> Earth Legend
        legend = GamificationEngine.get_tier_badge(1250, 15000)
        self.assertEqual(legend["id"], "earth_legend")
        self.assertEqual(legend["name"], "Earth Legend")
        self.assertEqual(legend["medal"], "👑")

    def test_tier_progress_calculation(self):
        """Calculates progress percentage and remaining meals to next tier"""
        # Community protector with 150 meals (range 50 -> 250, target is 250)
        prog = GamificationEngine.calculate_next_tier_progress(150, 2000)
        self.assertEqual(prog["current_tier"], "Community Protector")
        self.assertEqual(prog["next_tier"], "Eco Champion")
        self.assertEqual(prog["meals_needed"], 100)
        self.assertEqual(prog["progress_percent"], 50.0)

    def test_classify_donor_category(self):
        """Classifies donor based on donor_type and naming conventions"""
        rest_doc = {"name": "Grand Taj Caterers", "donor_type": "Organisation"}
        self.assertEqual(GamificationEngine.classify_donor_category(rest_doc), "restaurant")

        coll_doc = {"name": "Engineering College Campus Mess", "donor_type": "Organisation"}
        self.assertEqual(GamificationEngine.classify_donor_category(coll_doc), "college")

        ind_doc = {"name": "Ramesh Kumar", "donor_type": "Individual Donor"}
        self.assertEqual(GamificationEngine.classify_donor_category(ind_doc), "individual")

    def test_donor_karma_aggregation_and_leaderboard(self):
        """Verifies full donor karma computation and leaderboard generation with mock db"""
        donor_id = ObjectId()
        mock_user = {
            "_id": donor_id,
            "name": "Nandhini Gourmet Kitchen",
            "email": "nandhini@test.com",
            "role": "donor",
            "donor_type": "Restaurant / Caterer",
            "city": "Ballari"
        }

        mock_donations = [
            {
                "_id": ObjectId(),
                "donor_id": str(donor_id),
                "status": "Delivered",
                "items": [{"name": "Rice & Sambhar", "quantity": 30.0, "unit": "kg"}] # 30 kg ~ 90 meals
            },
            {
                "_id": ObjectId(),
                "donor_id": str(donor_id),
                "status": "Delivered",
                "items": [{"name": "Veg Meals", "quantity": 60.0, "unit": "plates"}] # 60 meals
            }
        ]

        mock_feedbacks = [
            {
                "_id": ObjectId(),
                "target_user_id": str(donor_id),
                "author_role": "recipient",
                "rating": 5.0,
                "quality_rating": 5.0,
                "packaging_rating": 5.0,
                "punctuality_rating": 5.0,
                "feedback_text": "Generous warm donation for our shelter!",
                "karma_points_awarded": 160
            }
        ]

        mock_db = {
            'users': MockCollection([mock_user]),
            'donations': MockCollection(mock_donations),
            'feedbacks': MockCollection(mock_feedbacks)
        }

        stats = GamificationEngine.calculate_donor_karma(donor_id, mock_db)
        # Total meals = 90 + 60 = 150
        self.assertEqual(stats["meals_donated"], 150.0)
        self.assertEqual(stats["completed_deliveries"], 2)
        # Meals karma = 150 * 10 = 1500; Delivery karma = 2 * 50 = 100; Feedback karma = 160 -> Total = 1760
        self.assertEqual(stats["meals_karma"], 1500)
        self.assertEqual(stats["delivery_karma"], 100)
        self.assertEqual(stats["feedback_karma"], 160)
        self.assertEqual(stats["total_karma"], 1760)
        self.assertEqual(stats["tier_badge"]["name"], "Community Protector")

        # Test leaderboard generation
        leaderboard = GamificationEngine.get_leaderboard(mock_db, category="restaurant", timeframe="all_time")
        self.assertTrue(len(leaderboard) >= 1)
        # Verify rank 1 has highest karma
        self.assertEqual(leaderboard[0]["rank"], 1)
        self.assertTrue(leaderboard[0]["total_karma"] >= leaderboard[1]["total_karma"])

    def test_leaderboard_rest_api_endpoint(self):
        """Tests the GET /api/leaderboard endpoint with categories and timeframes"""
        import json
        from app import app
        client = app.test_client()

        # All categories
        resp = client.get('/api/leaderboard?category=all&timeframe=all_time')
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])
        self.assertTrue(len(data["leaderboard"]) > 0)
        self.assertEqual(data["leaderboard"][0]["rank"], 1)

        # Restaurant category filter
        resp_rest = client.get('/api/leaderboard?category=restaurant&timeframe=monthly')
        self.assertEqual(resp_rest.status_code, 200)
        data_rest = json.loads(resp_rest.data)
        self.assertTrue(data_rest["success"])
        for entry in data_rest["leaderboard"]:
            self.assertEqual(entry["category"], "restaurant")

        # College category filter
        resp_coll = client.get('/api/leaderboard?category=college&timeframe=all_time')
        self.assertEqual(resp_coll.status_code, 200)
        data_coll = json.loads(resp_coll.data)
        self.assertTrue(data_coll["success"])
        for entry in data_coll["leaderboard"]:
            self.assertEqual(entry["category"], "college")

    def test_feedback_submission_awards_karma_to_donor(self):
        """Verifies that submitting feedback via REST API calculates karma and updates donor gamification"""
        import json
        import app as flask_app_module

        # Mock collections to avoid live MongoDB connection requirement
        mock_users = MockCollection()
        mock_donations = MockCollection()
        mock_feedbacks = MockCollection()
        mock_audit = MockCollection()

        flask_app_module.users_collection = mock_users
        flask_app_module.donations_collection = mock_donations
        flask_app_module.feedbacks_collection = mock_feedbacks
        flask_app_module.admin_audit_logs = mock_audit
        flask_app_module.db = {
            'users': mock_users,
            'donations': mock_donations,
            'feedbacks': mock_feedbacks,
            'admin_audit_logs': mock_audit
        }

        client = flask_app_module.app.test_client()

        # Create test donor and completed donation
        donor_oid = ObjectId()
        donor_doc = {
            "_id": donor_oid,
            "name": "Grand Palace Banquets",
            "email": f"donor_{str(donor_oid)}@test.com",
            "role": "donor",
            "donor_type": "Restaurant / Caterer",
            "karma_points": 0
        }
        mock_users.insert_one(donor_doc)

        don_oid = ObjectId()
        don_doc = {
            "_id": don_oid,
            "donor_id": str(donor_oid),
            "status": "Delivered",
            "items": [{"name": "Basmati Biryani", "quantity": 40.0, "unit": "plates"}]
        }
        mock_donations.insert_one(don_doc)

        # Submit 5-star review from NGO
        payload = {
            "rating": 5.0,
            "quality_rating": 5.0,
            "packaging_rating": 5.0,
            "punctuality_rating": 5.0,
            "feedback_text": "Exceptional hot meals for all 40 children at the shelter!",
            "author_role": "recipient",
            "author_name": "Hope Shelter Foundation"
        }

        resp = client.post(f"/api/donations/{str(don_oid)}/feedback", json=payload)
        self.assertEqual(resp.status_code, 201)
        res_data = json.loads(resp.data)
        self.assertTrue(res_data["success"])
        self.assertIn("karma_points_awarded", res_data)
        self.assertGreater(res_data["karma_points_awarded"], 100)
        self.assertIn("donor_gamification", res_data)

        # Check donor's gamification profile endpoint
        profile_resp = client.get(f"/api/donors/{str(donor_oid)}/gamification")
        self.assertEqual(profile_resp.status_code, 200)
        profile_data = json.loads(profile_resp.data)
        self.assertTrue(profile_data["success"])
        gam = profile_data["gamification"]
        self.assertGreater(gam["total_karma"], 0)
        self.assertGreater(gam["feedback_karma"], 0)
        self.assertIn(gam["tier_badge"]["id"], ["green_seedling", "community_protector"])


if __name__ == '__main__':
    unittest.main()
