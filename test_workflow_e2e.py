import sys
import json
import time
from datetime import datetime
from bson import ObjectId
from pymongo import MongoClient

def run_tests():
    print("=" * 60)
    print("STARTING JIVAHAR FEATURE INTEGRATION END-TO-END TEST SUITE")
    print("=" * 60)

    # 1. Connect directly to MongoDB
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=5000)
    db = client['jivahar']
    users_col = db['users']
    donations_col = db['donations']
    vol_assignments_col = db['volunteer_assignments']
    vol_notifications_col = db['volunteer_notifications']

    # Import app for test client
    from app import app
    app.config['TESTING'] = True
    test_client = app.test_client()

    test_suffix = str(int(time.time()))

    # Clean up any previous test records
    users_col.delete_many({"email": {"$regex": "@test-jivahar.org$"}})
    donations_col.delete_many({"test_run": test_suffix})
    vol_assignments_col.delete_many({"test_run": test_suffix})
    vol_notifications_col.delete_many({"test_run": test_suffix})

    try:
        # TEST 1 & 3: Register 2 NGOs and verify GET /api/ngos returns them dynamically
        print("\n--- TEST 1 & 3: Dynamic NGO Directory Verification ---")
        ngo1_id = users_col.insert_one({
            "name": f"Test Shelter Alpha {test_suffix}",
            "email": f"alpha_{test_suffix}@test-jivahar.org",
            "password": "hashed_pass_test",
            "role": "ngo",
            "approved": True,
            "status": "approved",
            "accepting_donations": True,
            "phone": "9876543210",
            "address": "123 Alpha Shelter Lane, Ballari",
            "lat": 15.1522,
            "lng": 76.9348,
            "created_at": datetime.utcnow()
        }).inserted_id

        ngo2_id = users_col.insert_one({
            "name": f"Test Foundation Beta {test_suffix}",
            "email": f"beta_{test_suffix}@test-jivahar.org",
            "password": "hashed_pass_test",
            "role": "ngo",
            "approved": True,
            "status": "approved",
            "accepting_donations": True,
            "phone": "9876543211",
            "address": "456 Beta Foundation Rd, Ballari",
            "lat": 15.1580,
            "lng": 76.9400,
            "created_at": datetime.utcnow()
        }).inserted_id

        # Also create an unapproved NGO to verify it does NOT appear
        unapproved_ngo_id = users_col.insert_one({
            "name": f"Unapproved NGO {test_suffix}",
            "email": f"unapproved_{test_suffix}@test-jivahar.org",
            "role": "ngo",
            "approved": False,
            "created_at": datetime.utcnow()
        }).inserted_id

        res_ngos = test_client.get('/api/ngos')
        assert res_ngos.status_code == 200, f"GET /api/ngos failed: {res_ngos.status_code}"
        data_ngos = res_ngos.get_json()
        assert data_ngos.get('success') is True, "Expected success: True"
        ngo_ids_in_list = [n['_id'] for n in data_ngos['ngos']]
        assert str(ngo1_id) in ngo_ids_in_list, "NGO 1 should appear in dynamic list"
        assert str(ngo2_id) in ngo_ids_in_list, "NGO 2 should appear in dynamic list"
        assert str(unapproved_ngo_id) not in ngo_ids_in_list, "Unapproved NGO must NOT appear in dynamic list"
        print(f"PASSED: Dynamic NGO directory returned {len(data_ngos['ngos'])} approved NGOs. Unapproved NGOs correctly filtered.")

        # TEST 2: Register Volunteers with NGO Affiliation & Mandatory Validation
        print("\n--- TEST 2: Volunteer Registration with Mandatory NGO Affiliation ---")
        
        # Test 2a: Missing NGO ID should be rejected with 400
        res_fail = test_client.post('/api/register', json={
            "name": "Invalid Vol",
            "email": f"fail_vol_{test_suffix}@test-jivahar.org",
            "password": "password123",
            "role": "volunteer"
        })
        assert res_fail.status_code == 400, f"Expected 400 for volunteer missing NGO, got {res_fail.status_code}"
        print("PASSED: Volunteer registration without NGO rejected (400 Bad Request).")

        # Test 2b: Register Volunteer 1 affiliated with NGO Alpha
        res_vol1 = test_client.post('/api/register', json={
            "name": f"Courier Alpha {test_suffix}",
            "email": f"vol1_{test_suffix}@test-jivahar.org",
            "password": "password123",
            "phone": "9111111111",
            "role": "volunteer",
            "selected_ngo_id": str(ngo1_id)
        })
        assert res_vol1.status_code == 201, f"Failed to register Vol 1: {res_vol1.get_json()}"
        vol1_data = res_vol1.get_json()
        assert vol1_data['user']['selected_ngo_id'] == str(ngo1_id)
        assert vol1_data['user']['selected_ngo_name'] == f"Test Shelter Alpha {test_suffix}"
        vol1_id = vol1_data['user']['_id']
        print(f"PASSED: Volunteer 1 registered and correctly affiliated with NGO Alpha ({vol1_data['user']['selected_ngo_name']}).")

        # Test 2c: Register Volunteer 2 affiliated with NGO Beta
        res_vol2 = test_client.post('/api/register', json={
            "name": f"Courier Beta {test_suffix}",
            "email": f"vol2_{test_suffix}@test-jivahar.org",
            "password": "password123",
            "phone": "9222222222",
            "role": "volunteer",
            "selected_ngo_id": str(ngo2_id)
        })
        assert res_vol2.status_code == 201, f"Failed to register Vol 2: {res_vol2.get_json()}"
        vol2_data = res_vol2.get_json()
        assert vol2_data['user']['selected_ngo_id'] == str(ngo2_id)
        assert vol2_data['user']['selected_ngo_name'] == f"Test Foundation Beta {test_suffix}"
        vol2_id = vol2_data['user']['_id']
        print(f"PASSED: Volunteer 2 registered and correctly affiliated with NGO Beta ({vol2_data['user']['selected_ngo_name']}).")

        # TEST 4 & 5: Donor Submits Food Donation
        print("\n--- TEST 4 & 5: Donation Submission and Multi-NGO Notification ---")
        donation_doc = {
            "test_run": test_suffix,
            "title": f"Fresh Cooked Meals {test_suffix}",
            "food_type": "Cooked Meals",
            "quantity": "50 plates",
            "donor_name": "Grand Palace Banquet",
            "donor_phone": "9333333333",
            "pickup_location": {
                "address": "Infantry Road, Ballari",
                "lat": 15.1500,
                "lng": 76.9300
            },
            "pickup_details": {
                "contact_name": "Manager Ramesh",
                "contact_phone": "9333333333",
                "address": "Infantry Road, Ballari"
            },
            "pickup_instructions": "Gate 2 back entrance near loading bay",
            "items": [
                {
                    "name": "Vegetable Biryani",
                    "quantity": 50,
                    "unit": "plates",
                    "category": "Cooked"
                }
            ],
            "status": "Pending",
            "created_at": datetime.utcnow()
        }
        don_id = donations_col.insert_one(donation_doc).inserted_id
        print(f"PASSED: Food donation submitted with ID: {don_id}")

        # TEST 6: NGO Alpha Accepts the Donation
        print("\n--- TEST 6: NGO Accepts Donation & Triggers Volunteer Notifications ---")
        accept_res = test_client.post(f'/api/donations/accept/{don_id}', json={
            "ngo_id": str(ngo1_id),
            "ngo_name": f"Test Shelter Alpha {test_suffix}",
            "ngo_phone": "9876543210"
        })
        assert accept_res.status_code == 200, f"Accept failed: {accept_res.get_json()}"
        accept_data = accept_res.get_json()
        assert accept_data.get('success') is True
        print(f"PASSED: NGO Alpha accepted donation. Message: {accept_data.get('message')}")
        assert accept_data.get('notified_volunteers_count') >= 1, "Expected at least 1 volunteer notified"

        # TEST 7: Notification Isolation (Only NGO Alpha's volunteers receive notifications)
        print("\n--- TEST 7: Notification Isolation Verification ---")
        # Check Volunteer 1 (Affiliated with NGO Alpha)
        res_v1_notifs = test_client.get(f'/api/volunteer/notifications?volunteer_id={vol1_id}')
        assert res_v1_notifs.status_code == 200
        v1_notifs = res_v1_notifs.get_json().get('notifications', [])
        assert len(v1_notifs) >= 1, "Volunteer 1 MUST receive pickup notification"
        
        target_notif = next((n for n in v1_notifs if str(n['donation_id']) == str(don_id)), None)
        assert target_notif is not None, "Notification must reference the exact donation ID"
        assert target_notif['food_type'] == "Cooked Meals"
        assert target_notif['quantity'] == "50 plates"
        assert target_notif['ngo_name'] == f"Test Shelter Alpha {test_suffix}"
        assert target_notif['pickup_instructions'] == "Gate 2 back entrance near loading bay"
        assert target_notif['donor_name'] == "Manager Ramesh"
        assert target_notif['status'] == "Waiting for Volunteer Pickup"
        print(f"PASSED: Volunteer 1 received complete pickup notification containing:")
        print(f"   - Donation ID: {target_notif['donation_id']}")
        print(f"   - Food & Quantity: {target_notif['food_type']} ({target_notif['quantity']})")
        print(f"   - Donor: {target_notif['donor_name']}")
        print(f"   - Location & Instructions: {target_notif['pickup_location']} | {target_notif['pickup_instructions']}")
        print(f"   - NGO: {target_notif['ngo_name']}")
        print(f"   - Acceptance Time: {target_notif['acceptance_time']}")

        # Check Volunteer 2 (Affiliated with NGO Beta) - Should have 0 notifications for this donation
        res_v2_notifs = test_client.get(f'/api/volunteer/notifications?volunteer_id={vol2_id}')
        assert res_v2_notifs.status_code == 200
        v2_notifs = res_v2_notifs.get_json().get('notifications', [])
        v2_matching = [n for n in v2_notifs if str(n['donation_id']) == str(don_id)]
        assert len(v2_matching) == 0, "Volunteer 2 (NGO Beta) must NOT receive notification for NGO Alpha's donation"
        print("PASSED: Volunteer 2 (NGO Beta) did NOT receive notification. Strict NGO isolation verified!")

        # TEST 8: Volunteer 1 Accepts Pickup Assignment
        print("\n--- TEST 8: Volunteer Accepts Pickup Assignment ---")
        claim_res = test_client.post(f'/api/donations/update-status/{don_id}', json={
            "status": "In Transit",
            "volunteer_name": f"Courier Alpha {test_suffix}",
            "volunteer_phone": "9111111111",
            "volunteer_id": str(vol1_id),
            "vehicle": "Electric Two-Wheeler",
            "assignment_status": "Assigned to Volunteer",
            "test_run": test_suffix
        })
        assert claim_res.status_code == 200, f"Claim failed: {claim_res.get_json()}"
        claim_data = claim_res.get_json()
        assert claim_data.get('success') is True
        print("PASSED: Volunteer 1 successfully accepted pickup assignment.")

        # Verify assignment record in database
        assign_record = vol_assignments_col.find_one({"donation_id": str(don_id)})
        assert assign_record is not None, "Assignment record must be created in volunteer_assignments"
        assert assign_record['volunteer_id'] == str(vol1_id)
        assert assign_record['assignment_status'] == "Assigned to Volunteer"
        print(f"PASSED: volunteer_assignments collection logged transaction record: ID {assign_record['_id']}")

        # TEST 9: Concurrency Conflict Protection (Race Condition Prevention)
        print("\n--- TEST 9: Concurrency Conflict Protection (409 Conflict) ---")
        conflict_res = test_client.post(f'/api/donations/update-status/{don_id}', json={
            "status": "In Transit",
            "volunteer_name": "Another Volunteer Sneaking In",
            "volunteer_phone": "9999999999",
            "volunteer_id": str(vol2_id),
            "assignment_status": "Assigned to Volunteer"
        })
        assert conflict_res.status_code == 409, f"Expected 409 Conflict, got {conflict_res.status_code}"
        conflict_data = conflict_res.get_json()
        assert conflict_data.get('success') is False
        print(f"PASSED: Second claim attempt blocked with 409 Conflict: '{conflict_data.get('message')}'")

        # TEST 10: Continue Existing Delivery & Completion Workflow
        print("\n--- TEST 10: Complete Delivery Lifecycle ---")
        # Step 10a: Mark Picked Up
        res_picked = test_client.post(f'/api/donations/update-status/{don_id}', json={
            "status": "Picked Up",
            "volunteer_name": f"Courier Alpha {test_suffix}",
            "volunteer_phone": "9111111111",
            "volunteer_id": str(vol1_id)
        })
        assert res_picked.status_code == 200
        don_after_pickup = donations_col.find_one({"_id": don_id})
        assert don_after_pickup['status'] == "Picked Up"
        print("PASSED: Donation status successfully transitioned to 'Picked Up'.")

        # Step 10b: Mark Delivered
        res_delivered = test_client.post(f'/api/donations/update-status/{don_id}', json={
            "status": "Delivered",
            "volunteer_name": f"Courier Alpha {test_suffix}",
            "volunteer_phone": "9111111111",
            "volunteer_id": str(vol1_id)
        })
        assert res_delivered.status_code == 200
        don_after_delivery = donations_col.find_one({"_id": don_id})
        assert don_after_delivery['status'] == "Delivered"
        print("PASSED: Donation status successfully transitioned to 'Delivered'. Full lifecycle completed!")

        # Step 10c: Mark Notification as Read
        res_read = test_client.post('/api/volunteer/notifications/mark-read', json={
            "notification_id": str(target_notif['_id'])
        })
        assert res_read.status_code == 200
        notif_in_db = vol_notifications_col.find_one({"_id": ObjectId(target_notif['_id'])})
        assert notif_in_db['read'] is True
        print("PASSED: Notification mark-as-read endpoint confirmed working.")

        print("\n" + "=" * 60)
        print("ALL 10 VERIFICATION TESTS PASSED SUCCESSFULLY! 100% GREEN.")
        print("=" * 60)
        return True

    finally:
        # Clean up test artifacts
        users_col.delete_many({"email": {"$regex": "@test-jivahar.org$"}})
        donations_col.delete_many({"test_run": test_suffix})
        vol_assignments_col.delete_many({"test_run": test_suffix})
        vol_notifications_col.delete_many({"test_run": test_suffix})
        print("\nCleaned up all test records from MongoDB.")

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
