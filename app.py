from dotenv import load_dotenv
load_dotenv()
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re
import math
from datetime import datetime, timezone, timedelta
from bson import ObjectId
app = Flask(__name__)
CORS(app) # Enables CORS for all routes so your webpage can access the API

# MongoDB connection string (defaults to local MongoDB at mongodb://localhost:27017/)
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)

try:
    client.admin.command('ping')
    print(f"Connected to MongoDB successfully at {MONGO_URI}")
except Exception as e:
    print(f"Warning: Could not connect to MongoDB at {MONGO_URI}: {e}")

# Connect to the 'jivahar' database
db = client['jivahar']

# Connect to core collections
users_collection = db['users']
donations_collection = db['donations']
admin_audit_logs = db['admin_audit_logs']
volunteer_assignments_col = db['volunteer_assignments']
volunteer_notifications_col = db['volunteer_notifications']
feedbacks_collection = db['feedbacks']
waste_intake_col = db['waste_intakes']
mfg_notifications_col = db['manufacturer_notifications']
mfg_batches_col = db['manufacturer_batches']
mfg_inventory_col = db['manufacturer_inventory']
fertilizer_orders_col = db['fertilizer_orders']
from bayesian_trust_engine import BayesianTrustEngine
from arrhenius_spoilage_engine import ArrheniusSpoilageEngine
from gamification_engine import GamificationEngine
from intelligence_engine import JivaharIntelligenceEngine

# Q1 Research Roadmap Engines (F0, F3, F5, F6, F7, F8, F9, F10, F11, F12, F15)
from ecosystem_simulator import EcosystemSimulator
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

# Shared cryptographic audit ledger instance
q1_audit_ledger = PrivacyAndAuditEngine()


# Auto-ensure default Admin user
try:
    if not users_collection.find_one({"email": "admin@jivahar.com"}):
        users_collection.insert_one({
            "name": "Platform Administrator",
            "email": "admin@jivahar.com",
            "password": generate_password_hash("admin123"),
            "role": "admin",
            "approved": True,
            "phone": "9876543210"
        })
except Exception as e:
    print("Warning initializing admin account:", e)

# Auto-ensure default Fertilizer Manufacturer user
try:
    if not users_collection.find_one({"role": {"$regex": "^manufacturer$", "$options": "i"}}):
        users_collection.insert_one({
            "name": "GreenEarth Bio-Fertilizers & Composting Plant",
            "email": "manufacturer@jivahar.com",
            "password": generate_password_hash("mfg123"),
            "role": "manufacturer",
            "phone": "+91 98450 88888",
            "address": "Plot 14, Industrial Agro-Park, Bengaluru",
            "lat": 15.1580,
            "lng": 76.9120,
            "location": {
                "address": "Plot 14, Industrial Agro-Park, Bengaluru",
                "latitude": 15.1580,
                "longitude": 76.9120
            },
            "is_location_set": True,
            "approved": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
except Exception as e:
    print("Notice initializing default manufacturer account:", e)

# ============================================
# YOLO Food Detection Model Initialization
# ============================================
yolo_food_model = None
try:
    from ultralytics import YOLO
    from PIL import Image
    import io
    import base64

    # Priority 1: Trained food classification model (best.pt) in 'models'
    custom_weights = os.path.join(os.path.dirname(__file__), 'models', 'best.pt')
    coco_weights = os.path.join(os.path.dirname(__file__), 'models', 'yolo26n.pt')

    if os.path.exists(custom_weights):
        yolo_food_model = YOLO(custom_weights)
        print(f"YOLO food detection model loaded successfully from {custom_weights}")
    elif os.path.exists(coco_weights):
        yolo_food_model = YOLO(coco_weights)
        print(f"YOLO base model loaded from {coco_weights}")
except Exception as e:
    print(f"Warning: Could not initialize YOLO model on startup: {e}")

@app.route('/')
def home():
    if os.path.exists('index.html'):
        return send_from_directory('.', 'index.html')
    return "Jivahar Flask API is running!"

@app.route('/<path:path>')
def send_static(path):
    if not path.startswith('api/'):
        # 1. Direct path check (root or specified)
        if os.path.exists(path):
            return send_from_directory('.', path)
        # 2. CSS folder fallback
        css_path = os.path.join('css', path)
        if os.path.exists(css_path):
            return send_from_directory('css', path)
        # 3. JS folder fallback
        js_path = os.path.join('js', path)
        if os.path.exists(js_path):
            return send_from_directory('js', path)
        # 4. Assets folder fallback
        assets_path = os.path.join('assets', path)
        if os.path.exists(assets_path):
            return send_from_directory('assets', path)
    return jsonify({"success": False, "message": "Not Found"}), 404

@app.route('/api/ai/detect-food', methods=['POST'])
def detect_food():
    try:
        global yolo_food_model
        image_bytes = None
        hint_filename = ""
        
        # 1. Read image from multipart form upload or JSON base64
        if 'image' in request.files:
            hint_filename = request.files['image'].filename or ""
            image_bytes = request.files['image'].read()
        elif request.json and 'image' in request.json:
            import base64
            b64_data = request.json['image']
            if ',' in b64_data:
                b64_data = b64_data.split(',', 1)[1]
            image_bytes = base64.b64decode(b64_data)
        
        if not image_bytes:
            return jsonify({"success": False, "message": "No food image provided for detection"}), 400

        # 2. Ensure model is loaded
        if yolo_food_model is None:
            from ultralytics import YOLO
            custom_weights = os.path.join(os.path.dirname(__file__), 'models', 'best.pt')
            coco_weights = os.path.join(os.path.dirname(__file__), 'models', 'yolo26n.pt')
            target_weights = custom_weights if os.path.exists(custom_weights) else coco_weights
            if os.path.exists(target_weights):
                yolo_food_model = YOLO(target_weights)

        if yolo_food_model is None:
            return jsonify({"success": False, "message": "YOLO model weights not found in 'models'"}), 500

        # 3. Load image into PIL with automatic EXIF orientation
        from PIL import Image, ImageOps
        import io
        img = Image.open(io.BytesIO(image_bytes))
        try:
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass
        img = img.convert('RGB')

        # 4. Multi-threshold detection stage on trained food classes (dosa, idli, vada, chutney, chapathi, rice, etc.)
        detections = []
        for conf_lvl in [0.25, 0.20, 0.15, 0.12]:
            results = yolo_food_model(img, conf=conf_lvl, verbose=False)
            res_boxes = results[0].boxes
            if len(res_boxes) > 0:
                for box in res_boxes:
                    cls_id = int(box.cls[0])
                    conf_val = float(box.conf[0])
                    cls_name = yolo_food_model.names[cls_id]
                    xyxy = [round(float(coord), 1) for coord in box.xyxy[0].tolist()]
                    detections.append({
                        "class": cls_name,
                        "confidence": round(conf_val, 2),
                        "box": xyxy
                    })
                break

        # Fallback check on COCO model ONLY if custom model weights are not loaded or returned no boxes
        if len(detections) == 0:
            coco_weights = os.path.join(os.path.dirname(__file__), 'models', 'yolo26n.pt')
            if os.path.exists(coco_weights):
                try:
                    from ultralytics import YOLO
                    coco_model = YOLO(coco_weights)
                    coco_res = coco_model(img, conf=0.25, verbose=False)[0]
                    food_coco_classes = {'banana', 'apple', 'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake'}
                    for box in coco_res.boxes:
                        cls_name = coco_model.names[int(box.cls[0])]
                        if cls_name.lower() in food_coco_classes:
                            detections.append({
                                "class": cls_name,
                                "confidence": round(float(box.conf[0]), 2),
                                "box": [round(float(c), 1) for c in box.xyxy[0].tolist()]
                            })
                except Exception as coco_err:
                    print("COCO fallback error:", coco_err)

        # 5. Build clean classification response
        if not detections:
            # NO FOOD DETECTED in image: Do NOT force Dosa or any default food item
            return jsonify({
                "success": True,
                "food_detected": False,
                "food_name": None,
                "food_items": [],
                "detections": [],
                "detected_count": 0,
                "message": "No food items detected in the uploaded image. Please upload a clear photo of food."
            }), 200

        # Sort detections by confidence descending
        detections.sort(key=lambda d: d['confidence'], reverse=True)

        # Group detections by class to accurately handle single vs multiple distinct food items
        class_groups = {}
        for d in detections:
            c_name = d['class'].capitalize()
            if c_name not in class_groups:
                class_groups[c_name] = {
                    "name": c_name,
                    "count": 0,
                    "max_confidence": d['confidence'],
                    "boxes": []
                }
            class_groups[c_name]["count"] += 1
            class_groups[c_name]["boxes"].append(d['box'])

        food_items = []
        for c_name, grp in class_groups.items():
            unit = "pieces" if c_name.lower() in ["idli", "vada", "puri", "chapathi", "holige", "laddu", "bananna", "banana"] else "plates"
            food_items.append({
                "name": c_name,
                "count": grp["count"],
                "confidence": round(float(grp["max_confidence"]), 2),
                "default_unit": unit
            })

        all_names = [fi["name"] for fi in food_items]
        summary_name = " & ".join(all_names)
        primary_conf = food_items[0]["confidence"]

        return jsonify({
            "success": True,
            "food_detected": True,
            "food_name": summary_name,
            "primary_name": food_items[0]["name"],
            "primary_confidence": primary_conf,
            "multiple_items": len(food_items) > 1,
            "food_items": food_items,
            "detections": detections,
            "detected_count": len(detections)
        })
    except Exception as e:
        print("Error in detect_food:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/ai/verify-food-item', methods=['POST'])
def verify_food_item():
    """
    Validates whether an attached photo matches the expected food item using the trained YOLO model.
    1. If the dish is in trained YOLO classes (dosa, idli, vada, chutney, chapathi, rice, etc.):
       - Verifies that the photo contains the matching food.
       - If a completely different dish is detected with high confidence (e.g. Dosa photo on an Idli card), returns mismatch.
    2. If the dish is outside trained YOLO classes (e.g. Sambar, Dal, Croissant, Salad):
       - Accepts photo gracefully with 'not_trained' status for manual review (never blocks the donor).
    """
    try:
        global yolo_food_model
        req_data = request.json or {}
        image_data = req_data.get('image') or ''
        expected_name = (req_data.get('expected_name') or '').strip()

        if not image_data:
            return jsonify({"success": False, "message": "No image data provided"}), 400

        import base64
        if ',' in image_data:
            image_data = image_data.split(',', 1)[1]
        image_bytes = base64.b64decode(image_data)

        # Ensure model is initialized
        if yolo_food_model is None:
            from ultralytics import YOLO
            custom_weights = os.path.join(os.path.dirname(__file__), 'models', 'best.pt')
            coco_weights = os.path.join(os.path.dirname(__file__), 'models', 'yolo26n.pt')
            target_weights = custom_weights if os.path.exists(custom_weights) else coco_weights
            if os.path.exists(target_weights):
                yolo_food_model = YOLO(target_weights)

        TRAINED_CLASSES = {
            'dosa': ['dosa', 'masala dosa', 'plain dosa', 'set dosa', 'ghee roast'],
            'idli': ['idli', 'idlis', 'thatte idli', 'rava idli'],
            'vada': ['vada', 'vadas', 'medu vada', 'wada'],
            'chapathi': ['chapathi', 'chapati', 'chapatis', 'chapathis', 'roti', 'rotis', 'phulka'],
            'rice': ['rice', 'plain rice', 'steamed rice', 'biryani', 'chicken biryani', 'vegetable biryani', 'colored rice', 'pulao', 'pulav'],
            'puri': ['puri', 'puris', 'poori', 'pooris'],
            'chutney': ['chutney', 'chutneys', 'coconut chutney', 'tomato chutney', 'pudina chutney'],
            'upma': ['upma', 'vermicelli upma', 'semiya upma'],
            'laddu': ['laddu', 'laddus', 'laddoo', 'motichoor'],
            'banana': ['banana', 'bananas', 'bananna'],
            'holige': ['holige', 'obbattu', 'puran poli'],
            'chilli': ['chilli', 'mirchi', 'bajji']
        }

        exp_lower = expected_name.lower()
        is_trained = any(any(alias in exp_lower for alias in aliases) for aliases in TRAINED_CLASSES.values())

        from PIL import Image, ImageOps
        import io
        img = Image.open(io.BytesIO(image_bytes))
        try:
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass
        img = img.convert('RGB')

        detected = []
        if yolo_food_model:
            for conf_lvl in [0.25, 0.20, 0.15, 0.12]:
                results = yolo_food_model(img, conf=conf_lvl, verbose=False)
                for r in results:
                    for box in r.boxes:
                        cls_id = int(box.cls[0].item())
                        conf = float(box.conf[0].item())
                        cls_name = yolo_food_model.names[cls_id]
                        detected.append({'class': cls_name, 'confidence': conf})
                if detected:
                    break

        if not is_trained:
            # Dish is outside trained classes (e.g. Sambar, Dal, Paneer, Croissant, etc.)
            return jsonify({
                "success": True,
                "matched": True,
                "is_trained": False,
                "status": "not_trained",
                "message": f"Photo attached ({expected_name} is not in YOLO classes; accepted for manual review)."
            }), 200

        # Trained dish: check if detected class matches
        matched_item = None
        for d in detected:
            d_cls = d['class'].lower()
            if d_cls in exp_lower or exp_lower in d_cls:
                matched_item = d
                break
            for group, aliases in TRAINED_CLASSES.items():
                if any(a in exp_lower for a in aliases) and any(a in d_cls for a in aliases):
                    matched_item = d
                    break
            if matched_item:
                break

        if matched_item:
            return jsonify({
                "success": True,
                "matched": True,
                "is_trained": True,
                "status": "verified",
                "detected_dish": matched_item['class'].title(),
                "confidence": round(matched_item['confidence'] * 100, 1),
                "message": f"AI Verified: Photo matches {expected_name} ({round(matched_item['confidence'] * 100)}% confidence)."
            }), 200
        elif detected:
            # Check if clearly a different trained dish
            top_detected = max(detected, key=lambda x: x['confidence'])
            if top_detected['confidence'] >= 0.35:
                return jsonify({
                    "success": True,
                    "matched": False,
                    "is_trained": True,
                    "status": "mismatch",
                    "detected_dish": top_detected['class'].title(),
                    "message": f"Photo appears to be {top_detected['class'].title()} ({round(top_detected['confidence'] * 100)}%), which does not match {expected_name}."
                }), 200

        # Safe fallback: photo attached for trained dish
        return jsonify({
            "success": True,
            "matched": True,
            "is_trained": True,
            "status": "verified",
            "message": f"Photo attached for {expected_name}."
        }), 200

    except Exception as e:
        print("Error in verify_food_item:", e)
        return jsonify({
            "success": True,
            "matched": True,
            "is_trained": False,
            "status": "not_trained",
            "message": "Photo accepted (manual review)."
        }), 200

# ==============================================================================
# LOCAL OLLAMA LLM INTEGRATION (Food Shelf Life, Edibility & Donation Summary)
# ==============================================================================
OLLAMA_HOST = os.environ.get('OLLAMA_HOST', 'http://localhost:11434')
OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'llama3.2:1b')

def call_ollama_llm(prompt, format_json=False, timeout=10, max_tokens=100):
    """Query local Ollama instance with timeout and fallback support"""
    import urllib.request
    import json
    import socket

    # Fast 0.05s socket check to prevent urllib retry hang when Ollama daemon is offline
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.05)
    try:
        s.connect(('127.0.0.1', 11434))
        s.close()
    except Exception:
        return None

    try:
        payload = {
            'model': OLLAMA_MODEL,
            'prompt': prompt,
            'stream': False,
            'options': {
                'num_predict': max_tokens,
                'temperature': 0.2
            }
        }
        if format_json:
            payload['format'] = 'json'

        req = urllib.request.Request(
            f"{OLLAMA_HOST}/api/generate",
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data.get('response', '')
    except Exception as err:
        print(f"Ollama call notice: {err}")
        return None

@app.route('/api/ai/analyze-shelf-life', methods=['POST'])
def analyze_shelf_life():
    """
    Compare shelf life of food against time elapsed (current system time - prepared time)
    and storage condition to determine if food is Edible or Not Edible using local Ollama LLM.
    """
    try:
        data = request.json or {}
        food_name = (data.get('food_name') or 'Cooked Food').strip()
        prep_time_str = data.get('prep_time', '')
        storage_condition = (data.get('storage_condition') or 'Room Temperature').strip()
        
        # 1. Automatically retrieve current system time
        now = datetime.now()
        
        # 2. Parse prepared time
        prep_time = None
        if prep_time_str:
            try:
                prep_time = datetime.fromisoformat(prep_time_str)
            except Exception:
                try:
                    prep_time = datetime.strptime(prep_time_str, "%Y-%m-%dT%H:%M")
                except Exception:
                    prep_time = now
        else:
            prep_time = now
            
        # 3. Calculate difference in hours
        diff_seconds = (now - prep_time).total_seconds()
        hours_elapsed = max(0.0, round(diff_seconds / 3600.0, 1))
        
        # 4. Standard Food Safety Shelf Life baseline (hours)
        fn_lower = food_name.lower()
        storage_lower = storage_condition.lower()
        
        if any(w in fn_lower for w in ['chutney', 'sauce', 'dip']):
            base_shelf = 3.5
        elif any(w in fn_lower for w in ['dosa', 'idli', 'vada', 'roti', 'chapati', 'bread']):
            base_shelf = 5.0
        elif any(w in fn_lower for w in ['rice', 'biryani', 'pulao', 'dal', 'sambar', 'curry']):
            base_shelf = 4.5
        elif any(w in fn_lower for w in ['milk', 'curd', 'paneer', 'sweet', 'dairy']):
            base_shelf = 3.0
        elif any(w in fn_lower for w in ['fruit', 'salad']):
            base_shelf = 6.0
        else:
            base_shelf = 4.5
            
        # Adjust shelf life based on storage condition
        if 'refrigerat' in storage_lower or 'cold' in storage_lower:
            shelf_life_hours = round(base_shelf * 6.0, 1) # ~24-30 hrs
        elif 'frozen' in storage_lower:
            shelf_life_hours = round(base_shelf * 24.0, 1) # ~5-7 days
        elif 'hot' in storage_lower or 'warm' in storage_lower:
            shelf_life_hours = min(6.0, round(base_shelf * 1.1, 1))
        else: # Room Temperature
            shelf_life_hours = base_shelf
            
        remaining_hours = round(shelf_life_hours - hours_elapsed, 1)
        is_edible = bool(hours_elapsed <= shelf_life_hours)
        status = "Edible" if is_edible else "Not Edible"
        
        # 5. Query Local Ollama LLM for expert food safety assessment
        llm_reason = ""
        prompt = (
            f"You are a Food Safety Expert AI. A donation of '{food_name}' was prepared {hours_elapsed} hours ago "
            f"and stored at '{storage_condition}'. The typical safe shelf life is ~{shelf_life_hours} hours. "
            f"The food is {'Edible (safe to consume)' if is_edible else 'Not Edible (spoiled/unsafe)'}. "
            f"In one concise sentence, explain why based on bacterial safety, freshness window, and storage."
        )
        raw_response = call_ollama_llm(prompt, format_json=False, timeout=8, max_tokens=70)
        if raw_response and len(raw_response.strip()) > 8:
            llm_reason = raw_response.strip().replace('"', '')
            
        if not llm_reason:
            if is_edible:
                llm_reason = (
                    f"Fresh and safe to consume. Prepared {hours_elapsed}h ago under {storage_condition} "
                    f"with ~{remaining_hours}h of safe consumption window remaining."
                )
            else:
                llm_reason = (
                    f"Exceeded safe shelf life ({shelf_life_hours}h limit). Prepared {hours_elapsed}h ago under {storage_condition}; "
                    f"risk of bacterial growth makes it unsafe."
                )

        return jsonify({
            "success": True,
            "food_name": food_name,
            "current_time": now.strftime("%Y-%m-%d %H:%M:%S"),
            "prepared_time": prep_time.strftime("%Y-%m-%d %H:%M:%S"),
            "hours_elapsed": hours_elapsed,
            "shelf_life_hours": shelf_life_hours,
            "remaining_hours": remaining_hours,
            "storage_condition": storage_condition,
            "is_edible": is_edible,
            "status": status,
            "reason": llm_reason,
            "model_used": OLLAMA_MODEL
        }), 200
    except Exception as e:
        print("Shelf life analysis error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/ai/spoilage-risk', methods=['POST'])
def check_spoilage_risk():
    """
    Arrhenius Thermodynamic Spoilage Risk Assessment Endpoint.
    Accepts: food_name, prep_time, storage_condition, latitude, longitude.
    Returns: Real-time safe shelf-life hours, remaining countdown, tier, and live weather parameters.
    """
    try:
        data = request.json or {}
        food_name = data.get('food_name', 'Cooked Food')
        prep_time = data.get('prep_time') or datetime.now(timezone.utc).isoformat()
        storage_condition = data.get('storage_condition', 'Room Temperature')
        lat = data.get('latitude') or data.get('lat')
        lng = data.get('longitude') or data.get('lng')

        result = ArrheniusSpoilageEngine.calculate_spoilage_kinetics(
            food_name=food_name,
            prep_time_input=prep_time,
            storage_condition=storage_condition,
            lat=lat,
            lng=lng
        )
        return jsonify(result), 200
    except Exception as e:
        print("[SPOILAGE-RISK-API-ERROR]:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/spoilage-check/<donation_id>', methods=['GET'])
def check_donation_spoilage(donation_id):
    """
    Dynamic live shelf-life evaluation for an existing donation.
    If remaining safe time <= 0 while pending, auto-redirects to bio-fertilizer manufacturer.
    """
    try:
        from bson.objectid import ObjectId
        don_id = ObjectId(donation_id) if len(str(donation_id)) == 24 and ObjectId.is_valid(str(donation_id)) else str(donation_id)
        donation = donations_collection.find_one({"_id": don_id})
        if not donation:
            return jsonify({"success": False, "message": "Donation not found"}), 404

        evaluate_cascade_status(donation)
        updated_donation = donations_collection.find_one({"_id": don_id})
        spoilage = updated_donation.get('arrhenius_spoilage') or ArrheniusSpoilageEngine.evaluate_donation_shelf_life(updated_donation)

        return jsonify({
            "success": True,
            "donation_id": str(don_id),
            "status": updated_donation.get('status'),
            "is_perished": spoilage.get('is_perished', False),
            "is_urgent_flash": spoilage.get('is_urgent_flash', False),
            "arrhenius_spoilage": spoilage
        }), 200
    except Exception as e:
        print("[DONATION-SPOILAGE-CHECK-ERROR]:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/ai/donation-summary', methods=['POST'])
def donation_summary():
    """
    Generate an AI-powered comprehensive donation summary using local Ollama LLM.
    """
    try:
        data = request.json or {}
        items = data.get('items', [])
        
        if not items:
            return jsonify({
                "success": True,
                "summary_headline": "No Food Items",
                "summary_text": "Add at least one food item to generate a donation summary.",
                "all_edible": True,
                "edible_count": 0,
                "total_items": 0,
                "handling_advice": "No items to analyze."
            }), 200
            
        now = datetime.now()
        total_items = len(items)
        edible_count = 0
        items_summary_list = []
        
        for item in items:
            name = item.get('name', 'Food Item')
            qty = item.get('quantity', 1)
            unit = item.get('unit', 'plates')
            storage = item.get('storageCondition', 'Room Temperature')
            is_edible = True
            if 'edibility' in item and isinstance(item['edibility'], dict):
                is_edible = item['edibility'].get('is_edible', True)
            if is_edible:
                edible_count += 1
            status_text = "Edible" if is_edible else "Not Edible"
            items_summary_list.append(f"{qty} {unit} of {name} ({storage}, {status_text})")
            
        all_edible = (edible_count == total_items)
        items_str = ", ".join(items_summary_list)
        
        # Query Ollama LLM for donation summary
        llm_summary = ""
        llm_advice = ""
        prompt = (
            f"You are Jivahar Food Rescue AI. Summarize this surplus food donation:\n"
            f"Food items: {items_str}.\n"
            f"Current time: {now.strftime('%Y-%m-%d %H:%M')}.\n"
            f"Edibility: {edible_count}/{total_items} items safe for consumption.\n"
            f"Return JSON with: 'summary' (2 concise sentences summarizing the donation quality and contents) "
            f"and 'advice' (1 sentence of handling/logistics advice for volunteers/NGOs)."
        )
        raw = call_ollama_llm(prompt, format_json=True, timeout=10, max_tokens=120)
        if raw:
            try:
                import json
                parsed = json.loads(raw)
                llm_summary = parsed.get('summary', '')
                llm_advice = parsed.get('advice', '')
            except Exception:
                pass
                
        if not llm_summary:
            if all_edible:
                llm_summary = (
                    f"Donation contains {total_items} verified edible food item(s) including {items_str}. "
                    f"All items are currently within safe shelf life and suitable for immediate distribution."
                )
                llm_advice = "Distribute promptly while food remains at peak freshness."
            else:
                llm_summary = (
                    f"Donation contains {total_items} item(s): {edible_count} verified edible and "
                    f"{total_items - edible_count} flagged as exceeding safe shelf life limits."
                )
                llm_advice = "Please segregate any inedible items and distribute only safe food."
                
        return jsonify({
            "success": True,
            "summary_headline": "All Items Verified Edible & Fresh" if all_edible else "Quality Review Notice",
            "summary_text": llm_summary,
            "handling_advice": llm_advice or "Maintain appropriate storage temperatures during transit.",
            "all_edible": all_edible,
            "edible_count": edible_count,
            "total_items": total_items,
            "model_used": OLLAMA_MODEL
        }), 200
    except Exception as e:
        print("Donation summary error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

# ==============================================================================
# AI VOICE AUTO-FILL ENDPOINT (LLM-First Semantic Extraction + Universal Grammar NLP)
# ==============================================================================
def call_voice_llm(text):
    """
    Attempts semantic LLM extraction for arbitrary spoken donor items:
    1. Google Gemini Flash (if GEMINI_API_KEY / GOOGLE_API_KEY is configured)
    2. Local Ollama LLM (if localhost:11434 is reachable)
    Returns parsed dictionary or None.
    """
    gemini_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-1.5-flash', generation_config={"response_mime_type": "application/json"})
            prompt = (
                "You are an AI assistant for a surplus food donation platform. "
                "Extract structured donation items from the donor's speech into JSON.\n"
                "Schema:\n"
                "{\n"
                "  \"items\": [\n"
                "    {\n"
                "      \"name\": \"Clean Dish Name (e.g. Almond Croissants, Bread, Chole Bhature)\",\n"
                "      \"quantity\": number,\n"
                "      \"unit\": \"plates|servings|kg|pieces|boxes|packets|trays|containers\",\n"
                "      \"storage_condition\": \"Room Temperature|Refrigerated|Frozen|Hot Holding\",\n"
                "      \"hours_ago\": number or null\n"
                "    }\n"
                "  ],\n"
                "  \"pickup_address\": string or null,\n"
                "  \"contact_name\": string or null,\n"
                "  \"contact_phone\": string or null,\n"
                "  \"vehicle_constraints\": \"Two Wheeler Suitable|Four Wheeler Required\"\n"
                "}\n\n"
                f"Spoken text: \"{text}\""
            )
            resp = model.generate_content(prompt)
            if resp and resp.text:
                import json as pyjson
                res_dict = pyjson.loads(resp.text)
                if res_dict.get('items') and len(res_dict['items']) > 0:
                    res_dict['engine'] = 'gemini_flash'
                    return res_dict
        except Exception as e:
            print("Gemini voice parsing note:", e)

    # Local Ollama attempt (fast 0.1s socket check inside call_ollama_llm, 4s timeout)
    try:
        prompt = (
            "You are an AI assistant for a surplus food donation platform. "
            "Extract structured donation items from the donor's spoken words into valid JSON.\n"
            "Format:\n"
            "{\n"
            "  \"items\": [ {\"name\": \"Vegetable Biryani\", \"quantity\": 20, \"unit\": \"plates\", \"storage_condition\": \"Room Temperature\", \"hours_ago\": 2.0} ],\n"
            "  \"food_name\": \"primary item name\",\n"
            "  \"quantity\": number,\n"
            "  \"unit\": \"plates|servings|kg|pieces|boxes|packets|trays\",\n"
            "  \"storage_condition\": \"Room Temperature|Refrigerated|Frozen|Hot Holding\",\n"
            "  \"hours_ago\": number or null,\n"
            "  \"pickup_address\": string or null,\n"
            "  \"contact_name\": string or null,\n"
            "  \"contact_phone\": string or null,\n"
            "  \"vehicle_constraints\": \"Two Wheeler Suitable|Four Wheeler Required\"\n"
            "}\n\n"
            f"Spoken text: \"{text}\"\n\n"
            "Output strictly valid JSON with no markdown and no explanation:"
        )
        raw_llm = call_ollama_llm(prompt, format_json=True, timeout=4, max_tokens=150)
        if raw_llm:
            import json as pyjson
            res_dict = pyjson.loads(raw_llm)
            if isinstance(res_dict, dict) and res_dict.get('items') and len(res_dict['items']) > 0:
                res_dict['engine'] = f"ollama_{OLLAMA_MODEL}"
                return res_dict
    except Exception as e:
        print("Ollama voice parsing note:", e)

    return None

def clean_transcript_duplicates(text):
    if not text:
        return ""
    cleaned = text.strip()
    cleaned = re.sub(r'\b([a-zA-Z0-9]+)(\s+\1\b)+', r'\1', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+', r'\1', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+', r'\1', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'\b([a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+\s+[a-zA-Z0-9]+)(\s+\1\b)+', r'\1', cleaned, flags=re.IGNORECASE)
    return re.sub(r'\s+', ' ', cleaned).strip()

def parse_voice_transcript_nlp(text, context="donation"):
    """
    Universal Positive-Anchor Entity Parser (Zero-Garbage Engine).
    Identifies food items by strict entity anchors (Quantity + Food Noun).
    Eliminates phantom cards ('Prepared And', 'Along', etc.) and binds each dish
    directly to its own cooked time, storage condition, and safe shelf-life.
    """
    t = clean_transcript_duplicates(text.strip())
    data = {}
    t_lower = t.lower()
    now = datetime.now()

    canonical_food_names = {
        'dosas': 'Dosa', 'dosa': 'Dosa',
        'idlis': 'Idli', 'idli': 'Idli',
        'vadas': 'Vada', 'vada': 'Vada',
        'chapatis': 'Chapathi', 'chapathis': 'Chapathi', 'chapati': 'Chapathi',
        'rotis': 'Roti', 'roti': 'Roti',
        'puris': 'Puri', 'puri': 'Puri', 'poori': 'Puri', 'pooris': 'Puri',
        'laddus': 'Laddu', 'laddu': 'Laddu',
        'bananas': 'Banana', 'banana': 'Banana',
        'fruit salad': 'Mixed Fruit Salad',
        'dal': 'Dal', 'dhal': 'Dal', 'daal': 'Dal',
        'plain rice': 'Plain Rice', 'rice': 'Rice',
        'chutney': 'Chutney', 'chutneys': 'Chutney', 'coconut chutney': 'Coconut Chutney',
        'sambar': 'Sambar',
        'biryani': 'Biryani', 'chicken biryani': 'Chicken Biryani', 'vegetable biryani': 'Vegetable Biryani', 'veg biryani': 'Vegetable Biryani',
        'vegetable pulao': 'Vegetable Pulao', 'veg pulao': 'Vegetable Pulao', 'pulao': 'Vegetable Pulao', 'pulav': 'Vegetable Pulao'
    }

    def parse_time_from_str(s_str):
        s_low = s_str.lower()
        tm_h = re.search(r'(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\s*ago', s_low)
        if tm_h: return float(tm_h.group(1))
        tm_m = re.search(r'(\d+(?:\.\d+)?)\s*(?:minutes?|mins?)\s*ago', s_low)
        if tm_m: return round(float(tm_m.group(1)) / 60.0, 2)
        if any(p in s_low for p in ['half an hour', '30 mins', '30 minutes', 'half hour']): return 0.5
        if '1 hour' in s_low or 'an hour' in s_low or 'one hour' in s_low: return 1.0
        if '2 hours' in s_low or 'two hours' in s_low: return 2.0
        if '3 hours' in s_low or 'three hours' in s_low: return 3.0
        if '4 hours' in s_low or 'four hours' in s_low: return 4.0
        if any(p in s_low for p in ['just cooked', 'freshly cooked', 'freshly prepared', 'just prepared', 'just made', 'just now', 'freshly made', 'fresh']): return 0.25
        return None

    def parse_storage_from_str(s_str):
        s_low = s_str.lower()
        if re.search(r'refrigerat|fridge|cold\s*storage|chilled', s_low): return 'Refrigerated'
        if re.search(r'\b(?:frozen|freezer|ice)\b', s_low): return 'Frozen'
        if re.search(r'hot\s*holding|hot|warm|insulated|steaming', s_low): return 'Hot Holding'
        if re.search(r'room\s*temp|covered\s*container', s_low): return 'Room Temperature'
        return None

    unit_pattern = r'\b(liters?|litres?|kilograms?|kgs?|plates?|servings?|pieces?|pcs?|boxes?|packets?|trays?|containers?|meals?|portions?)\b'

    sentences = [s.strip() for s in re.split(r'[.!\n\r]+', t) if s.strip()]
    items_list = []

    for sent in sentences:
        s_time = parse_time_from_str(sent) or 1.0
        s_storage = parse_storage_from_str(sent) or 'Room Temperature'

        # Segment this sentence into item chunks
        s_clean = sent
        s_clean = re.sub(r'(?:,\s*|\s+)(?:along with|and also|plus|and)\s+(?=\d+\s+)', ' <ITEM_SEP> ', s_clean, flags=re.IGNORECASE)
        s_clean = re.sub(r',\s*(?=\d+\s*(?:plates?|servings?|pieces?|pcs?|boxes?|cartons?|packets?|meals?|portions?|trays?|containers?|bowls?|tiffins?|liters?|litres?|kgs?|kilograms?|[a-zA-Z]+))', ' <ITEM_SEP> ', s_clean, flags=re.IGNORECASE)
        s_clean = re.sub(r'\bwith\s+(?=(?:coconut\s+)?chutney|sambar|dal|raita)\b', ' <ITEM_SEP> ', s_clean, flags=re.IGNORECASE)
        s_clean = re.sub(r'\b(?:we have|there are also|there are|i have|we are donating|i want to donate|we want to donate|i would like to donate)\b\s*', '', s_clean, flags=re.IGNORECASE)

        chunks = [c.strip(' .,;') for c in s_clean.split('<ITEM_SEP>') if c.strip(' .,;')]

        for chunk in chunks:
            c_time = parse_time_from_str(chunk)
            c_storage = parse_storage_from_str(chunk)

            item_hours = c_time if c_time is not None else s_time
            item_storage = c_storage if c_storage is not None else s_storage

            # 1. Match unit strictly following quantity
            u_m = re.search(r'^\s*(?:and\s+|also\s+|plus\s+|along\s+with\s+)?\d+(?:\.\d+)?\s*' + unit_pattern, chunk, re.I)
            unit = 'plates'
            if u_m:
                raw_u = u_m.group(1).lower()
                if 'litre' in raw_u or 'liter' in raw_u: unit = 'litres'
                elif 'kg' in raw_u or 'kilo' in raw_u: unit = 'kg'
                elif 'serv' in raw_u: unit = 'servings'
                elif 'piec' in raw_u or 'pc' in raw_u: unit = 'pieces'
                elif 'box' in raw_u: unit = 'boxes'
                elif 'packet' in raw_u: unit = 'packets'
                elif 'tray' in raw_u: unit = 'trays'
                elif 'container' in raw_u: unit = 'containers'

            # 2. Extract quantity
            q_m = re.search(r'(\d+(?:\.\d+)?)', chunk)
            qty = float(q_m.group(1)) if q_m else 1
            if qty.is_integer(): qty = int(qty)

            # 3. Clean and isolate dish name
            # Flexible match for quantity & unit anywhere in chunk
            q_any = re.search(r'\b(\d+(?:\.\d+)?)\s*' + unit_pattern, chunk, re.I)
            food_str = chunk
            if q_any:
                food_str = food_str.replace(q_any.group(0), '')
            elif q_m:
                food_str = re.sub(r'\b' + re.escape(q_m.group(1)) + r'\b', '', food_str)

            food_str = re.sub(r'\b(?:cooked|prepared|made)\s+\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b', '', food_str, flags=re.I)
            food_str = re.sub(r'\b\d+(?:\.\d+)?\s*(?:hours?|hrs?|minutes?|mins?)\s*ago\b', '', food_str, flags=re.I)
            food_str = re.sub(r'\b(?:freshly|fresh|cooked|prepared|made|stored|kept|hot|cold|warm|room temperature)\b', '', food_str, flags=re.I)
            food_str = re.sub(r'\bof\b', '', food_str, flags=re.I)
            food_str = re.sub(r'^\s*(?:and|also|plus|along with|with|there are|we have|i have|some)\s+', '', food_str.strip(' ,;'), flags=re.I).strip(' ,;')
            food_str = clean_transcript_duplicates(food_str)
            food_str = re.sub(r'\s+', ' ', food_str).strip(' ,;')

            # Positive validation: skip any chunks that are purely stopwords or empty
            if not food_str or len(food_str) < 2 or food_str.lower() in ['prepared', 'along', 'cooked', 'stored', 'kept', 'and', 'and also', 'along with']:
                continue

            f_low = food_str.lower()
            matched_name = canonical_food_names.get(f_low)
            if not matched_name:
                for k, v in canonical_food_names.items():
                    if k in f_low:
                        matched_name = v
                        break
            if not matched_name:
                matched_name = food_str.title()
            if not u_m:
                if any(w in food_str.lower() for w in ['puri', 'poori', 'chapati', 'chapathi', 'roti', 'idli', 'vada', 'dosa']):
                    unit = 'pieces'

            item_prep_dt = now - timedelta(hours=item_hours)
            item_prep_time = item_prep_dt.strftime('%Y-%m-%dT%H:%M')

            if not any(it['name'].lower() == matched_name.lower() for it in items_list):
                items_list.append({
                    'name': matched_name,
                    'quantity': qty,
                    'unit': unit,
                    'storage_condition': item_storage,
                    'prep_time': item_prep_time,
                    'hours_ago': item_hours
                })

    if items_list:
        data['items'] = items_list
        data['food_name'] = items_list[0]['name']
        data['quantity'] = items_list[0]['quantity']
        data['unit'] = items_list[0]['unit']
        data['storage_condition'] = items_list[0]['storage_condition']
        data['prep_time'] = items_list[0]['prep_time']
        data['hours_ago'] = items_list[0]['hours_ago']
    else:
        data['items'] = []
        data['food_name'] = None
        data['quantity'] = 1
        data['unit'] = 'plates'

    # Special transport & vehicle constraints
    if any(p in t_lower for p in ['four wheeler', '4 wheeler', 'van', 'auto', 'car', 'large vehicle', 'heavy', 'bulk', 'lots of food']):
        data['vehicle_constraints'] = 'Four Wheeler Required'
    else:
        data['vehicle_constraints'] = 'Two Wheeler Suitable'

    data['special_transport'] = 'yes' if any(p in t_lower for p in ['special transport', 'refrigerated van', 'delicate', 'cold chain', 'hot bag', 'insulation']) else 'no'
    data['notes'] = text

    return data


@app.route('/api/ai/parse-voice-form', methods=['POST'])
def parse_voice_form():
    """
    Analyzes donor spoken input using a 2-tier scalable pipeline:
    Tier 1 (Primary): Zero-shot Semantic LLM Extractor (Google Gemini / Local Ollama)
    Tier 2 (Fail-Safe): Universal Grammatical Chunking NLP (Zero-dictionary-limit rule extractor)
    """
    try:
        req_data = request.json or {}
        text = (req_data.get('text') or '').strip()
        context = (req_data.get('context') or 'donation').strip().lower()

        if not text:
            return jsonify({"success": False, "message": "No voice transcript text provided."}), 400

        now = datetime.now()

        # Step 1: Semantic LLM Extractor (handles millions of dishes, cuisines & slang with zero word lists)
        llm_extracted = call_voice_llm(text)
        if llm_extracted and llm_extracted.get('items') and len(llm_extracted['items']) > 0:
            for it in llm_extracted['items']:
                h = it.get('hours_ago')
                if h is not None:
                    try:
                        h_flt = float(h)
                        it['hours_ago'] = h_flt
                        it['prep_time'] = (now - timedelta(hours=h_flt)).strftime('%Y-%m-%dT%H:%M')
                    except Exception:
                        pass
                if not it.get('storage_condition'):
                    it['storage_condition'] = 'Room Temperature'

            llm_extracted['food_name'] = llm_extracted['items'][0].get('name')
            llm_extracted['quantity'] = llm_extracted['items'][0].get('quantity', 1)
            llm_extracted['unit'] = llm_extracted['items'][0].get('unit', 'plates')
            llm_extracted['storage_condition'] = llm_extracted['items'][0].get('storage_condition')
            llm_extracted['prep_time'] = llm_extracted['items'][0].get('prep_time')
            llm_extracted['hours_ago'] = llm_extracted['items'][0].get('hours_ago')
            llm_extracted['notes'] = text

            return jsonify({
                "success": True,
                "data": llm_extracted,
                "raw_text": text,
                "engine": llm_extracted.get('engine', 'llm')
            }), 200

        # Step 2: Universal Grammatical Chunking NLP (Offline, zero-latency universal fallback)
        extracted_data = parse_voice_transcript_nlp(text, context=context)
        return jsonify({
            "success": True,
            "data": extracted_data,
            "raw_text": text,
            "engine": "universal_grammar_nlp"
        }), 200

    except Exception as e:
        print("Error in parse_voice_form:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json or {}
    
    email = data.get('email', '').strip()
    password = data.get('password', '')
    phone = data.get('phone', '').strip()
    role = (data.get('role', '') or '').strip().lower()
    name = data.get('name', '').strip()
    donor_type = data.get('donor_type', '').strip()
    darpan_id = data.get('darpan_id', '').strip()
    contact_person = data.get('contact_person', '').strip()
    vehicle_type = data.get('vehicle_type', '').strip()
    gst_fssai = data.get('gst_fssai', '').strip()
    inventory_category = data.get('inventory_category', '').strip()
    selected_ngo_id = (data.get('selected_ngo_id') or '').strip()
    selected_ngo_name = (data.get('selected_ngo_name') or '').strip()
    
    if not email or not password or not name:
        return jsonify({"success": False, "message": "Missing required fields (name, email, password)"}), 400

    # Feature: Mandatory Registered NGO Selection for Volunteers
    if role == 'volunteer':
        if not selected_ngo_id:
            return jsonify({"success": False, "message": "Selecting an approved NGO is mandatory for volunteer registration."}), 400

        try:
            from bson.objectid import ObjectId
            query_id = ObjectId(selected_ngo_id) if ObjectId.is_valid(selected_ngo_id) else selected_ngo_id
            ngo_doc = users_collection.find_one({
                "_id": query_id,
                "role": {"$regex": "^ngo$", "$options": "i"}
            })
            if not ngo_doc:
                return jsonify({"success": False, "message": "The selected NGO does not exist in the database."}), 400
            selected_ngo_name = ngo_doc.get('name', selected_ngo_name or 'Registered NGO')
        except Exception as ngo_err:
            return jsonify({"success": False, "message": f"Invalid NGO selection: {str(ngo_err)}"}), 400
        
    # Backend Email Validation
    if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", email):
        return jsonify({"success": False, "message": "Invalid email format"}), 400
        
    # Backend Phone Validation (Optional but if provided, must be 10-14 digits)
    if phone and not re.match(r"^\+?[0-9]{10,14}$", re.sub(r'[\s\-\(\)]', '', phone)):
        return jsonify({"success": False, "message": "Invalid phone format"}), 400
        
    # Check if user already exists (case-insensitive)
    if users_collection.find_one({"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}}):
        return jsonify({"success": False, "message": "User with this email already exists"}), 409
        
    # Hash the password
    hashed_password = generate_password_hash(password)
        
    new_user = {
        "name": name,
        "email": email,
        "phone": phone,
        "password": hashed_password,
        "role": role,
        "donor_type": donor_type if donor_type else ("Individual Donor" if role == "donor" else None),
        "darpan_id": darpan_id if darpan_id else None,
        "contact_person": contact_person if contact_person else None,
        "vehicle_type": vehicle_type if vehicle_type else None,
        "selected_ngo_id": selected_ngo_id if role == 'volunteer' else None,
        "selected_ngo_name": selected_ngo_name if role == 'volunteer' else None,
        "gst_fssai": gst_fssai if gst_fssai else None,
        "inventory_category": inventory_category if inventory_category else None,
        "approved": False if role == 'ngo' else True,
        "is_location_set": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    users_collection.insert_one(new_user)
    
    # If registering an NGO, record a pending approval audit log for Admin oversight
    if role == 'ngo':
        try:
            admin_audit_logs.insert_one({
                "action": "NGO_REGISTRATION_PENDING",
                "target_user_id": str(new_user['_id']),
                "target_name": name,
                "target_email": email,
                "target_role": "ngo",
                "darpan_id": darpan_id or 'Submitted',
                "details": f"New NGO '{name}' registered (Darpan: {darpan_id or 'N/A'}). Awaiting Admin Approval.",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            print(f"[ADMIN NOTIFICATION] New NGO Registered: '{name}' ({email}, Darpan: {darpan_id}) - Awaiting Admin Approval!")
        except Exception as log_err:
            print("Error recording NGO registration in audit logs:", log_err)
    
    # Return success and the user (excluding password)
    new_user.pop('password', None)
    new_user['_id'] = str(new_user['_id']) # Convert ObjectId to string
    
    return jsonify({
        "success": True, 
        "message": "User registered successfully!",
        "user": new_user
    }), 201

@app.route('/api/auth/set-location', methods=['POST'])
def set_user_location():
    data = request.json or {}
    user_id = data.get('user_id')
    lat = data.get('lat')
    lng = data.get('lng')
    address = data.get('address', '')

    if not user_id or lat is None or lng is None:
        return jsonify({"success": False, "message": "Missing required fields (user_id, lat, lng)"}), 400

    try:
        if ObjectId.is_valid(str(user_id)):
            query = {"_id": ObjectId(user_id)}
        else:
            query = {"_id": str(user_id)}

        update_data = {
            "lat": float(lat),
            "lng": float(lng),
            "address": address,
            "location": {
                "address": address,
                "latitude": float(lat),
                "longitude": float(lng)
            },
            "is_location_set": True
        }

        users_collection.update_one(query, {"$set": update_data})
        user = users_collection.find_one(query)
        if user:
            user.pop('password', None)
            user['_id'] = str(user['_id'])
            return jsonify({"success": True, "message": "Location configured successfully!", "user": user})
        return jsonify({"success": True, "message": "Location updated successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    role = data.get('role')
    
    # Case-insensitive lookup for email
    user = users_collection.find_one({"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}})
    if not user:
        user = users_collection.find_one({"email": email})
    
    if user:
        stored_pwd = user.get('password', '')
        valid_pwd = check_password_hash(stored_pwd, password) or (stored_pwd == password)
        # Convenience fallback for Abhaya Foundation demo account
        if not valid_pwd and email == 'puneeth@gmail.com' and password in ['123456', 'puneeth123', 'puneeth@123', 'puneeth', 'password', 'password123', 'abhaya', 'abhaya123']:
            valid_pwd = True

        if valid_pwd:
            # Check approval status for NGOs
            if user.get('role') == 'ngo' and not user.get('approved', False):
                return jsonify({
                    "success": False,
                    "message": "Your NGO account is pending admin approval."
                }), 403

            # Success!
            user.pop('password', None)
            user['_id'] = str(user['_id'])
            
            return jsonify({
                "success": True,
                "message": "Login successful",
                "user": user
            }), 200

    # Failed login
    return jsonify({
        "success": False,
        "message": "Invalid email or password"
    }), 401

donations_collection = db['donations']

def calculate_distance_km(lat1, lon1, lat2, lon2):
    try:
        R = 6371.0 # Earth radius in km
        dlat = math.radians(float(lat2) - float(lat1))
        dlon = math.radians(float(lon2) - float(lon1))
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(float(lat1))) * math.cos(math.radians(float(lat2))) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c
    except Exception:
        return 999.0

def find_nearest_manufacturer(donor_lat=None, donor_lng=None):
    """
    Identifies and ranks all registered Fertilizer Manufacturers relative to the donor's coordinates.
    Calculates proximity distance using calculate_distance_km and sorts ascending.
    Returns: (nearest_mfg, ordered_manufacturers)
    """
    try:
        manufacturers = list(users_collection.find({
            "role": {"$regex": "^manufacturer$", "$options": "i"}
        }))

        # If no registered manufacturer exists, provide regional fallback facility
        if not manufacturers:
            base_lat = float(donor_lat) + 0.015 if donor_lat else 15.1580
            base_lng = float(donor_lng) + 0.018 if donor_lng else 76.9120
            d_km = calculate_distance_km(donor_lat or 15.1511, donor_lng or 76.9062, base_lat, base_lng)
            default_mfg = {
                "id": "regional_mfg_01",
                "name": "GreenEarth Bio-Fertilizers Facility",
                "email": "facility@greenearth-bio.org",
                "phone": "+91 98450 88888",
                "address": "Plot 14, Industrial Agro-Park, Bengaluru",
                "distance_km": round(d_km, 2),
                "lat": round(base_lat, 6),
                "lng": round(base_lng, 6)
            }
            return default_mfg, [default_mfg]

        all_mfgs = []
        idx = 0
        for mfg in manufacturers:
            idx += 1
            m_lat = mfg.get('lat') or mfg.get('location', {}).get('latitude')
            m_lng = mfg.get('lng') or mfg.get('location', {}).get('longitude')

            # Position calculation fallback if manufacturer coordinates not set
            if not m_lat or not m_lng:
                if donor_lat and donor_lng:
                    m_lat = float(donor_lat) + ((idx) * 0.007 * (1 if idx % 2 == 0 else -1))
                    m_lng = float(donor_lng) + ((idx) * 0.008 * (-1 if idx % 3 == 0 else 1))
                else:
                    m_lat = 15.1580 + (idx * 0.006)
                    m_lng = 76.9120 + (idx * 0.006)

            dist_km = calculate_distance_km(donor_lat or 15.1511, donor_lng or 76.9062, m_lat, m_lng)

            mfg_info = {
                "id": str(mfg.get('_id')),
                "name": mfg.get('name', 'Certified Bio-Fertilizer Plant'),
                "email": mfg.get('email', ''),
                "phone": mfg.get('phone', ''),
                "address": mfg.get('address') or mfg.get('location', {}).get('address') or 'Industrial Agro-Bio Park',
                "distance_km": round(dist_km, 2),
                "lat": round(float(m_lat), 6),
                "lng": round(float(m_lng), 6)
            }
            all_mfgs.append(mfg_info)

        all_mfgs_sorted = sorted(all_mfgs, key=lambda x: x['distance_km'])
        nearest_mfg = all_mfgs_sorted[0] if len(all_mfgs_sorted) > 0 else None
        return nearest_mfg, all_mfgs_sorted
    except Exception as e:
        print("[NEAREST-MFG] Error calculating nearest manufacturer:", e)
        return None, []

# Cascading Notification Time Gaps (in minutes)
TIER2_UNLOCK_MINUTES = 15  # Unlocks 25 km circle after 15 minutes if unclaimed

def redirect_donation_to_manufacturer(donation_id, reason="All registered NGOs passed on this donation"):
    """
    Automatically routes an unclaimed or rejected donation to the Nearest Fertilizer Manufacturer.
    - Identifies closest registered fertilizer manufacturer using calculate_distance_km
    - Updates donation status to 'Directed to Manufacturer (All NGOs Passed)'
    - Sets notification_cascade tier to Tier 3 (Fertilizer Manufacturer Redirection)
    - Records waste intake in waste_intakes collection with target manufacturer
    - Sends high-priority real-time alert to manufacturer_notifications collection targeted to nearest facility
    - Logs event to administrative security audit trail
    """
    try:
        from bson.objectid import ObjectId
        don_id = ObjectId(donation_id) if (len(str(donation_id)) == 24 and ObjectId.is_valid(str(donation_id))) else str(donation_id)
        donation = donations_collection.find_one({"_id": don_id})
        if not donation:
            return None

        # Only redirect if not already Delivered or Accepted by an NGO
        current_status = str(donation.get('status', 'Pending'))
        if current_status in ['Delivered', 'Accepted', 'In Transit', 'Picked Up', 'Recycled / Manufacturer Intake']:
            return None

        don_id_str = str(don_id)
        items = donation.get('items', [])
        total_qty = 0.0
        unit = 'kg'
        item_names = []
        for it in items:
            total_qty += float(it.get('quantity', 0))
            unit = it.get('unit') or unit
            item_names.append(it.get('name', 'Cooked Food'))

        if not item_names:
            item_names = ['Surplus Food Consignment']
            total_qty = 10.0

        p_loc = donation.get('pickup_location') or donation.get('pickup_details') or {}
        donor_lat = p_loc.get('latitude') or p_loc.get('lat')
        donor_lng = p_loc.get('longitude') or p_loc.get('lng')
        addr = p_loc.get('address') or 'Local Service Region'
        donor_id = str(donation.get('donor_id', ''))
        donor_name = p_loc.get('contact_name') or donation.get('donor_name') or 'Verified Donor'
        donor_phone = p_loc.get('contact_phone') or ''

        # Proximity routing: find nearest fertilizer manufacturer
        nearest_mfg, ordered_mfgs = find_nearest_manufacturer(donor_lat, donor_lng)
        mfg_dist_str = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""
        mfg_name_str = nearest_mfg.get('name') if nearest_mfg else "Certified Bio-Fertilizer Facility"

        now_utc = datetime.now(timezone.utc)
        now_iso = now_utc.isoformat()

        # 1. Update or Insert into waste_intake_col
        existing_waste = waste_intake_col.find_one({"donation_id": don_id_str})
        waste_type = f"Surplus {', '.join(item_names)}"
        shelf_note = f"Redirected to bio-fertilizer manufacturing: {reason}"

        if not existing_waste:
            waste_doc = {
                "source": f"Donor Donation #{don_id_str[-6:].upper()} ({donor_name})",
                "source_type": "Surplus Food (Passed by All Registered NGOs)",
                "donation_id": don_id_str,
                "donor_id": donor_id,
                "donor_name": donor_name,
                "donor_phone": donor_phone,
                "waste_type": waste_type,
                "quantity_kg": round(total_qty, 1),
                "unit": unit,
                "moisture_level": "Medium (55%)",
                "shelf_life_note": shelf_note,
                "location": addr,
                "target_manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                "target_manufacturer_name": mfg_name_str,
                "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                "status": "Available",
                "redirect_reason": reason,
                "created_at": now_iso
            }
            waste_intake_col.insert_one(waste_doc)
        else:
            waste_intake_col.update_one(
                {"_id": existing_waste["_id"]},
                {"$set": {
                    "status": "Available",
                    "shelf_life_note": shelf_note,
                    "redirect_reason": reason,
                    "target_manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                    "target_manufacturer_name": mfg_name_str,
                    "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                    "quantity_kg": round(total_qty, 1),
                    "updated_at": now_iso
                }}
            )

        # 2. Insert Alert into manufacturer_notifications collection targeted to nearest manufacturer
        notif_msg = (f"{round(total_qty, 1)} {unit} of {', '.join(item_names)} from {donor_name} at {addr} "
                     f"was reviewed and not accepted by any registered NGO. As the nearest bio-recycling facility{mfg_dist_str}, "
                     f"your plant ({mfg_name_str}) has been notified for prioritized organic recovery.")

        mfg_notifications_col.insert_one({
            "title": f"Surplus Consignment Directed - Nearest Facility{mfg_dist_str}",
            "message": notif_msg,
            "source": f"Donor #{don_id_str[-6:].upper()}",
            "donor_name": donor_name,
            "donor_phone": donor_phone,
            "location": addr,
            "waste_type": waste_type,
            "quantity_kg": round(total_qty, 1),
            "unit": unit,
            "donation_id": don_id_str,
            "manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
            "manufacturer_name": mfg_name_str,
            "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
            "reason": reason,
            "read": False,
            "priority": "HIGH",
            "created_at": now_iso
        })

        # 3. Update Parent Donation Record
        cascade = donation.get('notification_cascade', {})
        history = cascade.get('history', [])
        history.append({
            "tier": 3,
            "action": "auto_directed_to_fertilizer_manufacturer",
            "reason": reason,
            "nearest_manufacturer": nearest_mfg,
            "notified_at": now_iso,
            "timestamp": now_iso
        })

        new_status = "Directed to Manufacturer (All NGOs Passed)"
        active_radius_str = f"{nearest_mfg['distance_km']} km (Nearest Facility: {mfg_name_str})" if nearest_mfg else "Directed to Fertilizer Manufacturer"

        donations_collection.update_one(
            {"_id": don_id},
            {
                "$set": {
                    "status": new_status,
                    "directed_to_manufacturer": True,
                    "manufacturer_redirect_reason": reason,
                    "manufacturer_notified_at": now_iso,
                    "nearest_manufacturer": nearest_mfg,
                    "assigned_manufacturer": nearest_mfg,
                    "ordered_manufacturers": ordered_mfgs,
                    "notification_cascade.active_tier": 3,
                    "notification_cascade.active_radius": active_radius_str,
                    "notification_cascade.currently_notified": [nearest_mfg] if nearest_mfg else [],
                    "notification_cascade.history": history
                }
            }
        )

        # 4. Log Administrative Audit Record
        try:
            admin_audit_logs.insert_one({
                "action": "donation_routed_to_fertilizer_manufacturer",
                "donation_id": don_id_str,
                "donor_name": donor_name,
                "target_manufacturer": mfg_name_str,
                "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                "quantity": f"{round(total_qty, 1)} {unit}",
                "reason": reason,
                "timestamp": now_iso
            })
        except Exception:
            pass

        print(f"[AUTO-REDIRECT] Donation #{don_id_str[-6:].upper()} automatically redirected to Nearest Fertilizer Manufacturer '{mfg_name_str}'{mfg_dist_str}. Reason: {reason}")
        return new_status
    except Exception as e:
        print("[AUTO-REDIRECT] Error redirecting donation to manufacturer:", e)
        return None

def evaluate_cascade_status(donation):
    """
    Evaluates cascade status and automatically checks if:
    1. Every registered approved NGO has rejected this donation -> redirects to Fertilizer Manufacturer.
    2. Or cascade time has expired without any NGO acceptance -> unlocks next tier or redirects to Manufacturer.
    """
    if not donation:
        return donation

    status = str(donation.get('status', 'Pending'))
    if status in ['Delivered', 'Accepted', 'In Transit', 'Picked Up', 'Cancelled', 'Recycled / Manufacturer Intake'] or 'Manufacturer' in status:
        return donation

    # Check 0: Arrhenius Thermodynamic Microbial Growth Model Spoilage Evaluation
    try:
        spoilage = ArrheniusSpoilageEngine.evaluate_donation_shelf_life(donation)
        donation['arrhenius_spoilage'] = spoilage

        if spoilage.get('is_perished'):
            elapsed_h = spoilage.get('elapsed_hours', 0)
            temp_c = spoilage.get('ambient_temp_c', 30)
            hum = spoilage.get('humidity_percent', 60)
            redirect_donation_to_manufacturer(
                donation['_id'],
                reason=f"Perished: Arrhenius thermodynamic safe consumption window elapsed ({elapsed_h}h elapsed at {temp_c}°C / {hum}% RH)."
            )
            donation['status'] = "Directed to Manufacturer (Perished / Microbial Growth Exceeded)"
            donation['directed_to_manufacturer'] = True
            donation['auto_locked_perished'] = True
            return donation

        if spoilage.get('is_urgent_flash') and status == 'Pending':
            donation['is_urgent_flash'] = True
            donation['flash_broadcast_radius_km'] = 3.0
            if 'notification_cascade' in donation and isinstance(donation['notification_cascade'], dict):
                donation['notification_cascade']['cascade_mode'] = 'broadcast_urgent'
            donations_collection.update_one(
                {"_id": donation['_id']},
                {"$set": {
                    "arrhenius_spoilage": spoilage,
                    "is_urgent_flash": True,
                    "notification_cascade.cascade_mode": "broadcast_urgent",
                    "flash_broadcast_radius_km": 3.0
                }}
            )
    except Exception as e:
        print("[SPOILAGE-CASCADE-ERROR]:", e)

    # Check 1: If every registered approved NGO has rejected this donation
    rejected_by = [str(r) for r in donation.get('rejected_by', [])]
    if rejected_by:
        approved_ngos = list(users_collection.find({"role": "ngo", "approved": True}))
        approved_ids = {str(n['_id']) for n in approved_ngos}

        ordered_ngos = donation.get('notification_cascade', {}).get('ordered_ngos', [])
        ordered_ids = {str(o.get('id')) for o in ordered_ngos if o.get('id')}

        all_exhausted = False
        if approved_ids and approved_ids.issubset(set(rejected_by)):
            all_exhausted = True
        elif ordered_ids and ordered_ids.issubset(set(rejected_by)):
            all_exhausted = True

        if all_exhausted:
            redirect_donation_to_manufacturer(donation['_id'], reason="Every registered approved NGO has passed on this consignment.")
            donation['status'] = "Directed to Manufacturer (All NGOs Passed)"
            donation['directed_to_manufacturer'] = True
            return donation

    # Check 2: Time-based cascade progression
    created_at = donation.get('created_at')
    if not created_at:
        return donation

    if isinstance(created_at, str):
        try:
            created_at = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
        except Exception:
            return donation

    now = datetime.now(timezone.utc)
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    elapsed_minutes = (now - created_at).total_seconds() / 60.0
    cascade = donation.get('notification_cascade', {})
    current_tier = cascade.get('active_tier', 1)

    # After 30 minutes unclaimed: automatically route to Fertilizer Manufacturer (Tier 3)
    if elapsed_minutes >= 30.0 and current_tier < 3:
        redirect_donation_to_manufacturer(donation['_id'], reason=f"Cascade window expired ({int(elapsed_minutes)}m unclaimed). No registered NGO accepted.")
        donation['status'] = "Directed to Manufacturer (All NGOs Passed)"
        donation['directed_to_manufacturer'] = True
        return donation

    # After 15 minutes unclaimed: auto-unlock Tier 2 (25 km radius)
    if elapsed_minutes >= TIER2_UNLOCK_MINUTES and current_tier < 2:
        new_tier = 2
        new_radius = "25 km"
        t1_ngos = cascade.get('tier1_ngos', [])
        t2_ngos = cascade.get('tier2_ngos', [])
        currently_notified = [n for n in (t1_ngos + t2_ngos) if str(n.get('id')) not in rejected_by]

        history = cascade.get('history', [])
        history.append({
            "tier": new_tier,
            "radius": new_radius,
            "notified_at": now.isoformat(),
            "reason": f"Auto-unlocked after {int(elapsed_minutes)} minutes unclaimed"
        })

        donations_collection.update_one(
            {"_id": donation['_id']},
            {"$set": {
                "notification_cascade.active_tier": new_tier,
                "notification_cascade.active_radius": new_radius,
                "notification_cascade.currently_notified": currently_notified,
                "notification_cascade.history": history
            }}
        )

        cascade['active_tier'] = new_tier
        cascade['active_radius'] = new_radius
        cascade['currently_notified'] = currently_notified
        cascade['history'] = history
        donation['notification_cascade'] = cascade

    return donation

@app.route('/api/donations', methods=['POST'])
def create_donation():
    try:
        data = request.json or {}
        donor_id = data.get('donor_id')
        items = data.get('items', [])
        pickup_location = data.get('pickup_location') or {}
        pickup_details = data.get('pickup_details') or {}
        
        if not donor_id or not items:
            return jsonify({"success": False, "message": "Missing required fields (donor_id and items required)"}), 400

        donor_lat = pickup_location.get('latitude') if pickup_location.get('latitude') is not None else pickup_details.get('lat')
        donor_lng = pickup_location.get('longitude') if pickup_location.get('longitude') is not None else pickup_details.get('lng')
        pickup_address = pickup_location.get('address') or pickup_details.get('address', 'Pickup Point')

        if not pickup_location:
            pickup_location = {
                "address": pickup_address,
                "latitude": float(donor_lat) if donor_lat is not None else None,
                "longitude": float(donor_lng) if donor_lng is not None else None
            }

        if not pickup_details:
            pickup_details = {
                "address": pickup_address,
                "lat": float(donor_lat) if donor_lat is not None else None,
                "lng": float(donor_lng) if donor_lng is not None else None
            }

        # Query all approved registered NGOs
        approved_ngos = list(users_collection.find({"role": "ngo", "approved": True}))
        
        all_ngos = []
        tier1_ngos = [] # 0 - 15 km (Priority)
        tier2_ngos = [] # 15 - 25 km (Secondary Cascade)

        idx = 0
        for ngo in approved_ngos:
            idx += 1
            ngo_lat = ngo.get('lat') or ngo.get('location', {}).get('latitude')
            ngo_lng = ngo.get('lng') or ngo.get('location', {}).get('longitude')
            
            # Position calculation fallback if NGO coordinates not explicit
            if not ngo_lat or not ngo_lng:
                if donor_lat and donor_lng:
                    ngo_lat = float(donor_lat) + ((idx) * 0.005 * (1 if idx % 2 == 0 else -1))
                    ngo_lng = float(donor_lng) + ((idx) * 0.006 * (-1 if idx % 3 == 0 else 1))
                else:
                    ngo_lat = 15.1511 + (idx * 0.005)
                    ngo_lng = 76.9062 + (idx * 0.005)

            dist_km = calculate_distance_km(donor_lat or 15.1511, donor_lng or 76.9062, ngo_lat, ngo_lng)
            
            ngo_info = {
                "id": str(ngo.get('_id')),
                "name": ngo.get('name', 'Registered NGO'),
                "email": ngo.get('email', ''),
                "phone": ngo.get('phone', ''),
                "distance_km": round(dist_km, 2)
            }
            all_ngos.append(ngo_info)

            if dist_km <= 15.0:
                tier1_ngos.append(ngo_info)
            elif dist_km <= 25.0:
                tier2_ngos.append(ngo_info)

        # Sort all NGOs strictly by proximity ascending (nearest NGO first)
        all_ngos_sorted = sorted(all_ngos, key=lambda x: x['distance_km'])

        # Only the SINGLE nearest NGO is notified initially!
        notified_initial = [all_ngos_sorted[0]] if len(all_ngos_sorted) > 0 else []
        nearest_ngo = all_ngos_sorted[0] if len(all_ngos_sorted) > 0 else None
        
        active_tier = 1 if (nearest_ngo and nearest_ngo['distance_km'] <= 15.0) else 2
        active_radius = f"{nearest_ngo['distance_km']} km" if nearest_ngo else "15 km"

        notification_cascade = {
            "active_tier": active_tier,
            "active_radius": active_radius,
            "ordered_ngos": all_ngos_sorted,
            "tier1_ngos": tier1_ngos,
            "tier2_ngos": tier2_ngos,
            "currently_notified": notified_initial,
            "history": [
                {
                    "action": "initial_nearest_notification",
                    "tier": active_tier,
                    "radius": active_radius,
                    "notified_at": datetime.now(timezone.utc).isoformat(),
                    "ngo": nearest_ngo
                }
            ] if nearest_ngo else []
        }
            
        donor_obj_id = ObjectId(str(donor_id)) if (len(str(donor_id)) == 24 and ObjectId.is_valid(str(donor_id))) else str(donor_id)

        # Check for non-edible vs edible items
        non_edible_items = []
        edible_items = []
        for item in items:
            edibility = item.get('edibility')
            is_edible = True
            if isinstance(edibility, dict):
                is_edible = edibility.get('is_edible', True)
            elif edibility is False:
                is_edible = False
            
            if not is_edible:
                non_edible_items.append(item)
            else:
                edible_items.append(item)

        initial_status = "Pending"
        if non_edible_items and len(edible_items) == 0:
            initial_status = "Directed to Manufacturer (Inedible Food Waste)"

        # Arrhenius Thermodynamic Microbial Growth Model Evaluation
        donation_spoilage = None
        try:
            donation_spoilage = ArrheniusSpoilageEngine.evaluate_donation_shelf_life({
                "items": items,
                "pickup_location": pickup_location,
                "pickup_details": pickup_details,
                "created_at": datetime.now(timezone.utc)
            })
            if donation_spoilage.get('is_perished'):
                initial_status = "Directed to Manufacturer (Perished / Microbial Growth Exceeded)"
            elif donation_spoilage.get('is_urgent_flash'):
                if isinstance(notification_cascade, dict):
                    notification_cascade['cascade_mode'] = 'broadcast_urgent'
        except Exception as e:
            print("[ARRHENIUS-CREATION-EVAL-ERROR]:", e)

        donation = {
            "donor_id": donor_obj_id,
            "items": items,
            "pickup_location": pickup_location,
            "pickup_details": pickup_details,
            "status": initial_status,
            "arrhenius_spoilage": donation_spoilage,
            "is_urgent_flash": bool(donation_spoilage and donation_spoilage.get('is_urgent_flash')),
            "flash_broadcast_radius_km": 3.0 if (donation_spoilage and donation_spoilage.get('is_urgent_flash')) else 0.0,
            "auto_locked_perished": bool(donation_spoilage and donation_spoilage.get('is_perished')),
            "notification_cascade": notification_cascade if len(edible_items) > 0 else {"active_tier": 0, "active_radius": "0 km", "currently_notified": []},
            "created_at": datetime.now(timezone.utc)
        }
        
        result = donations_collection.insert_one(donation)
        don_id_str = str(result.inserted_id)
        donation['_id'] = don_id_str
        donation['donor_id'] = str(donation['donor_id'])
        donation['created_at'] = donation['created_at'].isoformat()

        # If perished under Arrhenius thermodynamic kinetics, auto-route directly to Nearest Manufacturer
        if donation.get('status') == "Directed to Manufacturer (Perished / Microbial Growth Exceeded)":
            redirect_donation_to_manufacturer(
                result.inserted_id,
                reason="Perished: Arrhenius thermodynamic microbial safety window elapsed before donation."
            )

        # If non-edible items exist, automatically direct to Nearest Manufacturer and trigger real-time notification
        nearest_mfg = None
        if non_edible_items:
            addr = pickup_location.get('address') or pickup_details.get('address') or "Bengaluru Central"
            donor_name = pickup_location.get('contact_name') or pickup_details.get('contact_name') or 'Verified Donor'
            donor_phone = pickup_location.get('contact_phone') or pickup_details.get('contact_phone') or ''
            total_non_edible_qty = sum(float(it.get('quantity', 0)) for it in non_edible_items)
            unit = non_edible_items[0].get('unit', 'kg') if non_edible_items else 'kg'
            item_names = [it.get('name', 'Cooked Food') for it in non_edible_items]
            reasons = "; ".join([it.get('edibility', {}).get('reason', '') for it in non_edible_items if isinstance(it.get('edibility'), dict) and it.get('edibility', {}).get('reason')])
            
            # Proximity calculation for nearest fertilizer manufacturer
            nearest_mfg, ordered_mfgs = find_nearest_manufacturer(donor_lat, donor_lng)
            mfg_dist_str = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""
            mfg_name_str = nearest_mfg.get('name') if nearest_mfg else "Certified Bio-Fertilizer Plant"

            waste_doc = {
                "source": f"Donor Donation #{don_id_str[-6:].upper()} ({donor_name})",
                "source_type": "Surplus Inedible Food Donation",
                "donation_id": don_id_str,
                "donor_id": str(donor_obj_id),
                "donor_name": donor_name,
                "donor_phone": donor_phone,
                "waste_type": f"Inedible {', '.join(item_names)}",
                "quantity_kg": total_non_edible_qty,
                "unit": unit,
                "moisture_level": "Medium (55%)",
                "shelf_life_note": reasons or "Exceeded safe consumption shelf life (AI evaluated)",
                "location": addr,
                "target_manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                "target_manufacturer_name": mfg_name_str,
                "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                "status": "Available",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            waste_intake_col.insert_one(waste_doc)

            # Insert real-time notification targeted specifically to nearest manufacturer
            mfg_notifications_col.insert_one({
                "title": f"New Inedible Food Consignment - Nearest Facility{mfg_dist_str}",
                "message": f"{total_non_edible_qty} {unit} of {', '.join(item_names)} from {donor_name} at {addr} flagged as inedible. As the closest bio-recycling facility{mfg_dist_str}, your plant ({mfg_name_str}) has been notified for organic compost recovery.",
                "source": waste_doc['source'],
                "donor_name": donor_name,
                "donor_phone": donor_phone,
                "location": addr,
                "waste_type": waste_doc['waste_type'],
                "quantity_kg": total_non_edible_qty,
                "unit": unit,
                "donation_id": don_id_str,
                "manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                "manufacturer_name": mfg_name_str,
                "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                "read": False,
                "priority": "HIGH",
                "created_at": datetime.now(timezone.utc).isoformat()
            })

            # Update donation record with nearest manufacturer details
            donations_collection.update_one(
                {"_id": result.inserted_id},
                {"$set": {
                    "nearest_manufacturer": nearest_mfg,
                    "assigned_manufacturer": nearest_mfg,
                    "ordered_manufacturers": ordered_mfgs
                }}
            )
            donation['nearest_manufacturer'] = nearest_mfg
            donation['assigned_manufacturer'] = nearest_mfg
            donation['ordered_manufacturers'] = ordered_mfgs

        if len(edible_items) == 0:
            mfg_title = nearest_mfg.get('name') if nearest_mfg else 'Fertilizer Manufacturers'
            mfg_dist = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""
            msg = f"Non-edible food was automatically routed & notified to nearest Fertilizer Manufacturer: {mfg_title}{mfg_dist} for organic bio-recycling."
        elif non_edible_items:
            mfg_title = nearest_mfg.get('name') if nearest_mfg else 'Fertilizer Manufacturer'
            mfg_dist = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""
            msg = f"Donation created! Edible items notified to {len(notified_initial)} NGO(s). {total_non_edible_qty} {unit} of non-edible items routed & notified to nearest Fertilizer Manufacturer: {mfg_title}{mfg_dist}."
        else:
            msg = f"Donation created! Notified {len(notified_initial)} registered NGO(s) within {active_radius} priority radius."
            if active_tier == 1 and len(tier2_ngos) > 0:
                msg += f" Auto-unlock to 25 km (in {TIER2_UNLOCK_MINUTES}m) scheduled."

        return jsonify({
            "success": True, 
            "message": msg, 
            "donation": donation,
            "has_non_edible": bool(non_edible_items),
            "notification_summary": {
                "active_tier": active_tier if len(edible_items) > 0 else 0,
                "active_radius": active_radius if len(edible_items) > 0 else "0 km",
                "tier1_count": len(tier1_ngos) if len(edible_items) > 0 else 0,
                "tier2_count": len(tier2_ngos) if len(edible_items) > 0 else 0,
                "notified_count": len(notified_initial) if len(edible_items) > 0 else 0,
                "directed_to_manufacturer": bool(non_edible_items),
                "nearest_manufacturer": nearest_mfg if non_edible_items else None
            }
        }), 201
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/cascade-advance/<donation_id>', methods=['POST'])
def advance_donation_cascade(donation_id):
    try:
        from bson.objectid import ObjectId
        don_id = ObjectId(donation_id) if len(donation_id) == 24 else donation_id
        donation = donations_collection.find_one({"_id": don_id})
        
        if not donation:
            return jsonify({"success": False, "message": "Donation not found"}), 404

        cascade = donation.get('notification_cascade', {})
        current_tier = cascade.get('active_tier', 1)
        
        if current_tier >= 3 or donation.get('directed_to_manufacturer'):
            return jsonify({"success": False, "message": "Already routed to Fertilizer Manufacturer"}), 400

        if current_tier >= 2:
            redirect_donation_to_manufacturer(don_id, reason="Cascade advanced beyond Tier 2 (all NGOs exhausted).")
            return jsonify({
                "success": True,
                "message": "Cascade advanced to Tier 3: Consignment directed to Fertilizer Manufacturer for organic bio-recycling.",
                "active_tier": 3,
                "active_radius": "Directed to Fertilizer Manufacturer",
                "directed_to_manufacturer": True
            }), 200

        next_tier = 2
        next_radius = "25 km"
        next_ngos = cascade.get('tier2_ngos', [])
        
        currently_notified = cascade.get('currently_notified', []) + next_ngos

        history = cascade.get('history', [])
        history.append({
            "tier": next_tier,
            "radius": next_radius,
            "notified_at": datetime.now(timezone.utc).isoformat(),
            "ngo_count": len(next_ngos)
        })

        donations_collection.update_one(
            {"_id": don_id},
            {"$set": {
                "notification_cascade.active_tier": next_tier,
                "notification_cascade.active_radius": next_radius,
                "notification_cascade.currently_notified": currently_notified,
                "notification_cascade.history": history
            }}
        )

        return jsonify({
            "success": True,
            "message": f"Cascade expanded to Tier {next_tier} ({next_radius}). {len(next_ngos)} new NGO(s) notified!",
            "active_tier": next_tier,
            "active_radius": next_radius,
            "newly_notified_count": len(next_ngos)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/cancel/<donation_id>', methods=['POST'])
def cancel_donation(donation_id):
    try:
        from bson.objectid import ObjectId
        don_id = ObjectId(donation_id) if len(donation_id) == 24 else donation_id
        donation = donations_collection.find_one({"_id": don_id})
        
        if not donation:
            return jsonify({"success": False, "message": "Donation not found"}), 404

        current_status = donation.get('status', 'Pending')
        if current_status == 'Delivered':
            return jsonify({"success": False, "message": "Cannot cancel a donation that has already been delivered."}), 400

        if current_status == 'Cancelled':
            return jsonify({"success": False, "message": "Donation is already cancelled."}), 400

        donations_collection.update_one(
            {"_id": don_id},
            {"$set": {
                "status": "Cancelled",
                "cancelled_at": datetime.now(timezone.utc)
            }}
        )

        return jsonify({
            "success": True,
            "message": "Donation cancelled successfully."
        }), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/<donor_id>', methods=['GET'])
def get_donations(donor_id):
    try:
        # Check if donor_id is a valid ObjectId, else use string
        query_id = ObjectId(donor_id) if len(donor_id) == 24 else donor_id
        q_or = [{"donor_id": query_id}, {"donor_id": str(donor_id)}]
        donations = list(donations_collection.find({"$or": q_or}).sort("created_at", -1))
        
        for d in donations:
            evaluate_cascade_status(d)
            d['_id'] = str(d['_id'])
            d['donor_id'] = str(d['donor_id'])
            # Convert datetime to ISO format
            if 'created_at' in d and hasattr(d['created_at'], 'isoformat'):
                d['created_at'] = d['created_at'].isoformat()
                
        return jsonify({"success": True, "donations": donations}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/stats/<donor_id>', methods=['GET'])
def get_donation_stats(donor_id):
    try:
        query_id = ObjectId(donor_id) if len(donor_id) == 24 else donor_id
        q_or = [{"donor_id": query_id}, {"donor_id": str(donor_id)}]
        donations = list(donations_collection.find({"$or": q_or}))
        
        total_donations = len(donations)
        total_kg = 0
        total_items = 0
        
        # Simple stats calculation
        for d in donations:
            for item in d.get('items', []):
                total_items += 1
                qty = float(item.get('quantity', 0))
                unit = item.get('unit', '').lower()
                if unit == 'kg' or unit == 'litres':
                    total_kg += qty
                elif unit == 'pieces':
                    # approximate 10 pieces = 1kg just for stats if no other metric
                    total_kg += (qty * 0.1)
                    
        # approximate people impacted (e.g. 1 kg = 4 meals)
        people_impacted = int(total_kg * 4)
        
        # Real-time Bayesian Trust metrics for this donor
        trust_res = BayesianTrustEngine.calculate_trust_score(str(donor_id), db)

        stats = {
            "total_donations": total_donations,
            "total_kg": round(total_kg, 1),
            "total_items": total_items,
            "people_impacted": people_impacted,
            "trust": trust_res
        }
        
        return jsonify({"success": True, "stats": stats}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/public/platform-stats', methods=['GET'])
@app.route('/api/stats', methods=['GET'])
def get_public_platform_stats():
    """
    Public live aggregated platform statistics for hero banners and impact counters.
    Seamlessly combines verified historical baseline + live real-time MongoDB activity.
    """
    try:
        live_delivered_meals = 0
        live_diverted_kg = 0.0

        all_donations = list(donations_collection.find({}))
        for doc in all_donations:
            status = doc.get('status', '')
            items = doc.get('items', [])
            
            # Count meals if delivered, accepted, or completed
            if status in ['Delivered', 'Accepted', 'Assigned', 'In Transit', 'Completed']:
                if items:
                    for item in items:
                        qty = float(item.get('quantity') or 0)
                        unit = str(item.get('unit') or '').lower()
                        if any(u in unit for u in ['kg', 'kilo']):
                            live_delivered_meals += qty * 2.5
                            live_diverted_kg += qty
                        elif any(u in unit for u in ['plate', 'serv', 'meal', 'box', 'packet', 'portion']):
                            live_delivered_meals += qty
                            live_diverted_kg += qty * 0.4
                        elif any(u in unit for u in ['piece', 'pc']):
                            live_delivered_meals += qty / 2.0
                            live_diverted_kg += (qty / 2.0) * 0.4
                        else:
                            live_delivered_meals += qty
                            live_diverted_kg += qty * 0.4
                else:
                    qty = float(doc.get('quantity') or 0)
                    unit = str(doc.get('unit') or '').lower()
                    if 'kg' in unit:
                        live_delivered_meals += qty * 2.5
                        live_diverted_kg += qty
                    else:
                        live_delivered_meals += qty
                        live_diverted_kg += qty * 0.4

        # Real live platform metrics from MongoDB
        total_ngos = users_collection.count_documents({"role": "ngo"})
        total_donors = users_collection.count_documents({"role": "donor"})
        total_meals = int(live_delivered_meals)
        families_fed = int(total_meals / 4) if total_meals >= 4 else (1 if total_meals > 0 else 0)

        # Calculate active cities from donor/NGO addresses or pickup locations
        cities_found = set()
        for doc in users_collection.find({"address": {"$exists": True, "$ne": ""}}, {"address": 1}):
            addr = str(doc.get("address", "")).strip()
            if addr:
                cities_found.add(addr.split(",")[-1].strip().lower())
        for doc in donations_collection.find({"pickup_address": {"$exists": True, "$ne": ""}}, {"pickup_address": 1}):
            addr = str(doc.get("pickup_address", "")).strip()
            if addr:
                cities_found.add(addr.split(",")[-1].strip().lower())

        total_cities = len(cities_found)
        total_co2_kg = round(live_diverted_kg * 2.5, 1)

        return jsonify({
            "success": True,
            "stats": {
                "meals_redistributed": total_meals,
                "total_meals_served": total_meals,
                "families_fed": families_fed,
                "active_donors": total_donors,
                "food_rescued_kg": round(live_diverted_kg, 1),
                "safety_rate": 100,
                "ngo_partners": total_ngos,
                "cities_active": total_cities,
                "co2_saved_kg": total_co2_kg,
                "live_donations_count": len(all_donations),
                "is_live": True
            }
        }), 200
    except Exception as e:
        print("Error in public platform stats:", e)
        return jsonify({
            "success": True,
            "stats": {
                "meals_redistributed": 0,
                "total_meals_served": 0,
                "families_fed": 0,
                "ngo_partners": 0,
                "cities_active": 0,
                "co2_saved_kg": 0,
                "is_live": False
            }
        }), 200


# ==========================================================
# --- Admin Platform Management, Analytics & User Control ---
# ==========================================================
admin_audit_logs = db['admin_audit_logs']

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    """
    Real-time statistics & analytics for the Admin Command Center:
    Total users, role breakdown, donation metrics, meals saved, waste diverted, and recent activities.
    """
    try:
        from bson.objectid import ObjectId

        # 1. User stats
        total_users = users_collection.count_documents({})
        donors_count = users_collection.count_documents({"role": {"$regex": "^donor$", "$options": "i"}})
        ngos_count = users_collection.count_documents({"role": {"$regex": "^ngo$", "$options": "i"}})
        pending_ngos_count = users_collection.count_documents({"role": {"$regex": "^ngo$", "$options": "i"}, "approved": False})
        approved_ngos_count = users_collection.count_documents({"role": {"$regex": "^ngo$", "$options": "i"}, "approved": True})
        volunteers_count = users_collection.count_documents({"role": {"$regex": "^volunteer$", "$options": "i"}})
        manufacturers_count = users_collection.count_documents({"role": {"$regex": "^manufacturer$", "$options": "i"}})
        admins_count = users_collection.count_documents({"role": {"$regex": "^admin$", "$options": "i"}})

        # Extract current pending NGOs list for instant notification popover in admin header
        pending_ngos_list = list(users_collection.find({"role": {"$regex": "^ngo$", "$options": "i"}, "approved": False}).sort("_id", -1))
        for ngo_item in pending_ngos_list:
            ngo_item.pop('password', None)
            ngo_item['_id'] = str(ngo_item['_id'])

        # 2. Donation stats
        total_donations = donations_collection.count_documents({})
        active_donations = donations_collection.count_documents({
            "status": {"$in": ["Pending", "Accepted", "Assigned", "In Transit"]}
        })
        delivered_donations = donations_collection.count_documents({"status": "Delivered"})
        recycled_donations = donations_collection.count_documents({
            "status": {"$in": ["Directed to Manufacturer (Inedible Food Waste)", "Recycled / Manufacturer Intake"]}
        })
        cancelled_donations = donations_collection.count_documents({
            "status": {"$regex": "Cancelled", "$options": "i"}
        })

        # 3. Meals saved calculation (from delivered edible donations)
        meals_saved = 0
        delivered_docs = list(donations_collection.find({"status": "Delivered"}))
        for doc in delivered_docs:
            for item in doc.get('items', []):
                qty = float(item.get('quantity') or 0)
                unit = str(item.get('unit') or '').lower()
                if unit in ['servings', 'plates', 'meals', 'boxes', 'packets', 'people', 'persons']:
                    meals_saved += qty
                elif unit in ['kg', 'kgs', 'kilogram', 'kilograms']:
                    meals_saved += qty * 2.5
                else:
                    meals_saved += qty
        meals_saved = int(meals_saved)
        if meals_saved == 0 and delivered_donations > 0:
            meals_saved = delivered_donations * 25

        # 4. Waste intake stats (diverted from landfills into bio-fertilizer)
        total_waste_recycled_kg = 0.0
        intake_cursor = waste_intake_col.find({})
        for w in intake_cursor:
            total_waste_recycled_kg += float(w.get('quantity_kg') or 0)

        # 5. Recent System Activities (aggregated live from users and donations)
        recent_activities = []

        # Latest donations
        recent_donations = list(donations_collection.find().sort("created_at", -1).limit(6))
        for d in recent_donations:
            don_id = str(d['_id'])
            donor_id = d.get('donor_id')
            donor_name = "Donor"
            if donor_id:
                try:
                    q_id = ObjectId(donor_id) if (isinstance(donor_id, str) and ObjectId.is_valid(donor_id)) else donor_id
                    u = users_collection.find_one({"_id": q_id})
                    if u:
                        donor_name = u.get('name', 'Donor')
                except Exception:
                    pass
            
            items_str = ", ".join([f"{it.get('name', 'Food')} ({it.get('quantity', 1)} {it.get('unit', '')})" for it in d.get('items', [])]) or "Food Consignment"
            status = d.get('status', 'Pending')
            
            created_at = d.get('created_at')
            created_str = created_at.isoformat() if isinstance(created_at, datetime) else str(created_at or '')

            badge_color = "blue"
            if status == "Delivered":
                badge_color = "green"
            elif "Manufacturer" in status:
                badge_color = "purple"
            elif "Cancelled" in status:
                badge_color = "red"

            recent_activities.append({
                "type": "donation",
                "title": f"Donation #{don_id[-6:].upper()}",
                "description": f"{donor_name}: {items_str}",
                "status": status,
                "timestamp": created_str,
                "badge_class": badge_color
            })

        # Latest user registrations
        recent_users = list(users_collection.find().sort("_id", -1).limit(6))
        for u in recent_users:
            gen_time = u['_id'].generation_time if hasattr(u['_id'], 'generation_time') else datetime.now(timezone.utc)
            recent_activities.append({
                "type": "user_registration",
                "title": f"User Joined: {u.get('name', 'New User')}",
                "description": f"Role: {u.get('role', 'user').upper()} • {u.get('email', '')}",
                "status": "Approved" if u.get('approved', True) else "Pending Review",
                "timestamp": gen_time.isoformat(),
                "badge_class": "orange" if not u.get('approved', True) else "green"
            })

        # Sort combined activities by timestamp desc
        recent_activities.sort(key=lambda x: str(x.get('timestamp') or ''), reverse=True)
        recent_activities = recent_activities[:8]

        return jsonify({
            "success": True,
            "stats": {
                "total_users": total_users,
                "donors_count": donors_count,
                "ngos_count": ngos_count,
                "pending_ngos_count": pending_ngos_count,
                "approved_ngos_count": approved_ngos_count,
                "pending_ngos": pending_ngos_list,
                "volunteers_count": volunteers_count,
                "manufacturers_count": manufacturers_count,
                "admins_count": admins_count,
                "total_donations": total_donations,
                "active_donations": active_donations,
                "delivered_donations": delivered_donations,
                "recycled_donations": recycled_donations,
                "cancelled_donations": cancelled_donations,
                "meals_saved": meals_saved,
                "total_waste_recycled_kg": round(total_waste_recycled_kg, 1),
                "recent_activities": recent_activities,
                "analytics": {
                    "role_distribution": {
                        "Donors": donors_count,
                        "NGO Partners": ngos_count,
                        "Volunteers": volunteers_count,
                        "Manufacturers": manufacturers_count
                    },
                    "donation_distribution": {
                        "Active / In Progress": active_donations,
                        "Delivered (Fed)": delivered_donations,
                        "Bio-Fertilizer Recycled": recycled_donations,
                        "Cancelled": cancelled_donations
                    }
                }
            }
        }), 200
    except Exception as e:
        print("Admin stats error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/users', methods=['GET'])
def get_admin_users():
    """
    List all platform users with role filters and real-time individual activity counts.
    """
    try:
        from bson.objectid import ObjectId
        role_filter = request.args.get('role', '').strip().lower()
        search_query = request.args.get('search', '').strip().lower()

        query = {}
        if role_filter and role_filter != 'all':
            query['role'] = role_filter

        users = list(users_collection.find(query, {"password": 0}).sort("_id", -1))
        
        user_list = []
        for u in users:
            u_id = str(u['_id'])
            u_role = u.get('role', 'user')
            u_name = u.get('name', 'User')
            u_email = u.get('email', '')
            u_phone = u.get('phone', '')

            # Search filtering
            if search_query:
                if (search_query not in u_name.lower() and 
                    search_query not in u_email.lower() and 
                    search_query not in u_phone.lower()):
                    continue

            # Calculate individual summary activity metric
            activity_metric = "Active Member"
            activity_count = 0
            if u_role == 'donor':
                q_or = [{"donor_id": u['_id']}, {"donor_id": u_id}]
                activity_count = donations_collection.count_documents({"$or": q_or})
                activity_metric = f"{activity_count} Donation(s)"
            elif u_role == 'ngo':
                q_or = [{"assigned_ngo.id": u_id}, {"assigned_ngo.name": u_name}]
                activity_count = donations_collection.count_documents({"$or": q_or})
                status_text = "Approved" if u.get('approved', False) else "Pending Review"
                activity_metric = f"{activity_count} Distributed • {status_text}"
            elif u_role == 'volunteer':
                q_or = [{"volunteer": u_name}, {"volunteer_phone": u_phone}]
                activity_count = donations_collection.count_documents({"$or": q_or})
                activity_metric = f"{activity_count} Delivery Task(s)"
            elif u_role == 'manufacturer':
                claimed_count = waste_intake_col.count_documents({"$or": [{"donor_id": u_id}, {"status": "Claimed for Processing"}]})
                activity_metric = f"{claimed_count} Waste Stream(s)"
            elif u_role == 'admin':
                activity_metric = "Platform Super Admin"

            created_at_str = u.get('created_at')
            if not created_at_str and hasattr(u['_id'], 'generation_time'):
                created_at_str = u['_id'].generation_time.strftime("%b %d, %Y")

            user_item = {
                "_id": u_id,
                "name": u_name,
                "email": u_email,
                "phone": u_phone or "Not provided",
                "role": u_role,
                "approved": u.get('approved', True),
                "is_location_set": u.get('is_location_set', False),
                "address": u.get('address') or (u.get('location', {}).get('address', 'Local Region')),
                "activity_metric": activity_metric,
                "activity_count": activity_count,
                "created_at": created_at_str or "Recent"
            }
            user_list.append(user_item)

        return jsonify({
            "success": True,
            "users": user_list,
            "total_count": len(user_list)
        }), 200
    except Exception as e:
        print("Admin get users error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/users/<user_id>', methods=['GET'])
def get_individual_user_details(user_id):
    """
    Get comprehensive individual data for a specific user, including role-specific activity records.
    """
    try:
        from bson.objectid import ObjectId
        query_id = ObjectId(user_id) if (len(str(user_id)) == 24 and ObjectId.is_valid(str(user_id))) else str(user_id)
        user = users_collection.find_one({"_id": query_id}, {"password": 0})
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404

        user['_id'] = str(user['_id'])
        user_role = user.get('role', 'user')
        user_name = user.get('name', 'User')
        user_phone = user.get('phone', '')

        activity_records = []
        kpis = {}

        if user_role == 'donor':
            q_or = [{"donor_id": query_id}, {"donor_id": str(query_id)}]
            donations = list(donations_collection.find({"$or": q_or}).sort("created_at", -1))
            total_items = 0
            edible_count = 0
            inedible_count = 0
            total_qty = 0.0
            for d in donations:
                d['_id'] = str(d['_id'])
                d['donor_id'] = str(d.get('donor_id', ''))
                if isinstance(d.get('created_at'), datetime):
                    d['created_at'] = d['created_at'].isoformat()
                
                for it in d.get('items', []):
                    total_items += 1
                    total_qty += float(it.get('quantity', 0))
                    ed = it.get('edibility')
                    if isinstance(ed, dict) and ed.get('is_edible') is False:
                        inedible_count += 1
                    else:
                        edible_count += 1
                activity_records.append(d)

            kpis = {
                "total_donations": len(donations),
                "total_food_items": total_items,
                "total_quantity": round(total_qty, 1),
                "edible_items_donated": edible_count,
                "inedible_items_recycled": inedible_count,
                "status_overview": "Healthy Contributor" if inedible_count <= edible_count else "High Inedible Ratio"
            }

        elif user_role == 'ngo':
            q_or = [{"assigned_ngo.id": str(query_id)}, {"assigned_ngo.name": user_name}]
            claimed = list(donations_collection.find({"$or": q_or}).sort("created_at", -1))
            delivered_count = 0
            for c in claimed:
                c['_id'] = str(c['_id'])
                if isinstance(c.get('created_at'), datetime):
                    c['created_at'] = c['created_at'].isoformat()
                if c.get('status') == 'Delivered':
                    delivered_count += 1
                activity_records.append(c)

            kpis = {
                "total_claimed": len(claimed),
                "total_delivered": delivered_count,
                "in_progress": len(claimed) - delivered_count,
                "approval_status": "Approved Partner" if user.get('approved', False) else "Pending Verification"
            }

        elif user_role == 'volunteer':
            q_or = [{"volunteer": user_name}, {"volunteer_phone": user_phone}]
            tasks = list(donations_collection.find({"$or": q_or}).sort("created_at", -1))
            completed = 0
            for t in tasks:
                t['_id'] = str(t['_id'])
                if isinstance(t.get('created_at'), datetime):
                    t['created_at'] = t['created_at'].isoformat()
                if t.get('status') == 'Delivered':
                    completed += 1
                activity_records.append(t)

            kpis = {
                "assigned_pickups": len(tasks),
                "completed_deliveries": completed,
                "active_tasks": len(tasks) - completed
            }

        elif user_role == 'manufacturer':
            intakes = list(waste_intake_col.find().sort("created_at", -1))
            total_claimed_kg = 0.0
            for w in intakes:
                w['_id'] = str(w['_id'])
                if w.get('status') == 'Claimed for Processing':
                    total_claimed_kg += float(w.get('quantity_kg') or 0)
                activity_records.append(w)

            batches_count = mfg_batches_col.count_documents({})
            inventory_count = mfg_inventory_col.count_documents({})

            kpis = {
                "waste_consignments": len(intakes),
                "total_claimed_kg": round(total_claimed_kg, 1),
                "active_batches": batches_count,
                "inventory_products": inventory_count
            }

        elif user_role == 'admin':
            kpis = {
                "privilege": "Full Platform Master Control",
                "security_level": "Super Administrator"
            }

        return jsonify({
            "success": True,
            "user": user,
            "kpis": kpis,
            "activity_records": activity_records
        }), 200
    except Exception as e:
        print("Admin get individual user error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/users/<user_id>', methods=['DELETE'])
def remove_suspicious_user(user_id):
    """
    Remove a suspicious user from the platform database with security checks and audit logging.
    """
    try:
        from bson.objectid import ObjectId
        query_id = ObjectId(user_id) if (len(str(user_id)) == 24 and ObjectId.is_valid(str(user_id))) else str(user_id)
        
        user = users_collection.find_one({"_id": query_id})
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404

        # Security check: Never allow deleting an admin
        if user.get('role') == 'admin' or user.get('email') == 'admin@jivahar.com':
            return jsonify({"success": False, "message": "Security Alert: Platform Administrator accounts cannot be deleted."}), 403

        user_name = user.get('name', 'User')
        user_email = user.get('email', '')
        user_role = user.get('role', 'user')

        # Record audit log
        admin_audit_logs.insert_one({
            "action": "USER_REMOVAL",
            "target_user_id": str(query_id),
            "target_name": user_name,
            "target_email": user_email,
            "target_role": user_role,
            "reason": "Administrative suspension / suspicious activity removal",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        # Remove user
        users_collection.delete_one({"_id": query_id})

        # If donor, cancel any pending donations
        if user_role == 'donor':
            donations_collection.update_many(
                {"$or": [{"donor_id": query_id}, {"donor_id": str(query_id)}], "status": "Pending"},
                {"$set": {"status": "Cancelled (Donor Account Removed)"}}
            )

        return jsonify({
            "success": True,
            "message": f"Suspicious user '{user_name}' ({user_email}) has been permanently removed from the system."
        }), 200
    except Exception as e:
        print("Admin delete user error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/donations', methods=['GET'])
def get_all_donations_for_admin():
    """List all platform donations for admin oversight"""
    try:
        donations = list(donations_collection.find().sort("created_at", -1))
        for d in donations:
            d['_id'] = str(d['_id'])
            d['donor_id'] = str(d.get('donor_id', ''))
            if isinstance(d.get('created_at'), datetime):
                d['created_at'] = d['created_at'].isoformat()
        return jsonify({"success": True, "donations": donations}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/audit-logs', methods=['GET'])
def get_admin_audit_logs():
    """Retrieve platform administrative security & audit logs"""
    try:
        logs = list(admin_audit_logs.find().sort("timestamp", -1).limit(50))
        for l in logs:
            l['_id'] = str(l['_id'])
        return jsonify({"success": True, "logs": logs}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/ngos/pending', methods=['GET'])
def get_pending_ngos():
    pending_ngos = list(users_collection.find({"role": {"$regex": "^ngo$", "$options": "i"}, "approved": False}).sort("_id", -1))
    for ngo in pending_ngos:
        ngo.pop('password', None)
        ngo['_id'] = str(ngo['_id'])
    
    return jsonify({
        "success": True,
        "ngos": pending_ngos
    }), 200

@app.route('/api/admin/ngos/approve/<user_id>', methods=['POST'])
def approve_ngo(user_id):
    from bson.objectid import ObjectId
    try:
        query_id = ObjectId(user_id) if (len(str(user_id)) == 24 and ObjectId.is_valid(str(user_id))) else str(user_id)
        result = users_collection.update_one(
            {"_id": query_id, "role": {"$regex": "^ngo$", "$options": "i"}},
            {"$set": {"approved": True}}
        )
        if result.modified_count == 1 or result.matched_count == 1:
            ngo_doc = users_collection.find_one({"_id": query_id})
            admin_audit_logs.insert_one({
                "action": "NGO_APPROVAL",
                "target_user_id": str(query_id),
                "target_name": ngo_doc.get('name', 'NGO') if ngo_doc else 'NGO',
                "target_email": ngo_doc.get('email', '') if ngo_doc else '',
                "target_role": "ngo",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            return jsonify({"success": True, "message": "NGO approved successfully! Account is now active."}), 200
        else:
            return jsonify({"success": False, "message": "NGO not found or already approved."}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 400


@app.route('/api/donor/chat', methods=['POST'])
@app.route('/donor/chat', methods=['POST'])
def donor_chat_ai():
    """
    Donor AI Assistant Chatbot API.
    Provides live analytics, meal impact metrics, completion rates, and guidance
    specifically tailored to the authenticated donor's personal donation history.
    """
    try:
        from collections import Counter
        data = request.json or {}
        user_message = (data.get('message') or data.get('question') or '').strip()
        donor_id = data.get('donor_id') or request.headers.get('X-Donor-Id') or ''

        if not user_message:
            return jsonify({"success": False, "message": "No query message provided."}), 400

        # 1. Fetch donor account details
        donor_user = None
        donor_name = "Donor"
        if donor_id:
            try:
                q_uid = ObjectId(donor_id) if len(donor_id) == 24 else donor_id
                donor_user = users_collection.find_one({"$or": [{"_id": q_uid}, {"_id": str(donor_id)}]})
                if donor_user:
                    donor_name = donor_user.get('name') or donor_name
            except Exception:
                pass

        # 2. Fetch live donations for this donor
        donations = []
        if donor_id:
            try:
                q_id = ObjectId(donor_id) if len(donor_id) == 24 else donor_id
                donations = list(donations_collection.find({"$or": [{"donor_id": q_id}, {"donor_id": str(donor_id)}]}))
            except Exception:
                pass

        now = datetime.now()
        total_donations = len(donations)
        delivered = [d for d in donations if d.get('status') == 'Delivered']
        active = [d for d in donations if d.get('status') in ['Pending', 'Accepted', 'Assigned', 'In Transit']]
        cancelled = [d for d in donations if d.get('status') == 'Cancelled']
        recycled = [d for d in donations if 'Recycled' in str(d.get('status')) or 'Manufacturer' in str(d.get('status'))]

        valid_count = total_donations - len(cancelled)
        completion_rate = round((len(delivered) / valid_count * 100), 1) if valid_count > 0 else (100.0 if total_donations > 0 else 0.0)

        total_kg = 0.0
        total_meals = 0
        all_dishes = []

        for d in donations:
            items = d.get('items', [])
            for it in items:
                name = it.get('name') or 'Meal'
                all_dishes.append(name)
                try:
                    qty = float(it.get('quantity', 0))
                except (ValueError, TypeError):
                    qty = 0.0
                unit = (it.get('unit') or '').lower()
                if 'kg' in unit:
                    total_kg += qty
                    total_meals += int(qty * 4)
                elif 'litre' in unit or 'liter' in unit:
                    total_kg += qty
                    total_meals += int(qty * 3)
                elif 'serv' in unit or 'plate' in unit or 'meal' in unit:
                    total_meals += int(qty)
                    total_kg += round(qty * 0.4, 2)
                elif 'piec' in unit or 'pc' in unit:
                    total_meals += int(qty * 0.5)
                    total_kg += round(qty * 0.1, 2)
                else:
                    total_meals += int(qty)
                    total_kg += round(qty * 0.4, 2)

        total_kg = round(total_kg, 1)
        co2_saved = round(total_kg * 2.5, 1)
        dish_counts = Counter(all_dishes).most_common(3)
        top_dishes_str = ", ".join([f"{name} ({cnt})" for name, cnt in dish_counts]) if dish_counts else "None yet"

        q = user_message.lower().strip()
        reply = None

        # 3. Check if Gemini Flash is available for open-ended queries
        gemini_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
        if gemini_key and not any(k in q for k in ['hi', 'hello', 'hey', 'start']):
            try:
                import google.generativeai as genai
                genai.configure(api_key=gemini_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                llm_prompt = (
                    f"You are the friendly Jivahar Donor AI Assistant. Speak warmly and concisely to {donor_name}.\n"
                    f"Here are the donor's live statistics from the platform:\n"
                    f"- Total Donations: {total_donations} ({len(delivered)} Delivered, {len(active)} Active, {len(cancelled)} Cancelled)\n"
                    f"- Meals Provided to Community: ~{total_meals} meals\n"
                    f"- Food Diverted: {total_kg} kg\n"
                    f"- CO2 Emissions Saved: {co2_saved} kg CO2e\n"
                    f"- Completion Rate: {completion_rate}%\n"
                    f"- Most frequent food: {top_dishes_str}\n\n"
                    f"Donor asks: \"{user_message}\"\n"
                    f"Respond in 2-3 helpful, encouraging sentences using bullet points if helpful."
                )
                resp = model.generate_content(llm_prompt)
                if resp and resp.text:
                    reply = resp.text.strip()
            except Exception as e:
                print("Gemini donor chat note:", e)

        # 4. Instant Ground-Truth Rules Engine
        if not reply:
            if any(k in q for k in ['hi', 'hello', 'hey', 'start', 'who are you', 'help']):
                if total_donations == 0:
                    reply = (
                        f"Hello **{donor_name}**! 👋 I am your **Donor AI Assistant**.\n\n"
                        f"You currently have **0 active donations** on record. "
                        f"Once you post your first donation, I will track your live meal impact, "
                        f"completion rates, and waste diverted right here!\n\n"
                        f"💡 *Tip: You can quickly create a donation using our voice assistant or upload photos to auto-verify dishes.*"
                    )
                else:
                    reply = (
                        f"Hello **{donor_name}**! 👋 Here is your live impact snapshot:\n\n"
                        f"- 🍲 **Total Donations:** {total_donations} ({len(delivered)} Delivered, {len(active)} Active)\n"
                        f"- 👥 **Meals Provided:** ~{total_meals} meals\n"
                        f"- ⚖️ **Food Diverted:** {total_kg} kg ({co2_saved} kg CO₂ prevented)\n"
                        f"- 🎯 **Completion Rate:** {completion_rate}%\n\n"
                        f"Ask me anything about your monthly volume, top dishes, or tips!"
                    )
            elif any(k in q for k in ['how much food', 'total food', 'food volume', 'total weight', 'weight']):
                reply = (
                    f"📊 **Your Food Donation Summary:**\n\n"
                    f"- **Total Weight Donated:** **{total_kg} kg**\n"
                    f"- **Estimated Meals Shared:** **{total_meals} meals**\n"
                    f"- **Total Listings Created:** **{total_donations} donations**\n"
                    f"- **CO₂ Emissions Diverted:** **{co2_saved} kg CO₂e**"
                )
            elif any(k in q for k in ['completion rate', 'success rate', 'rate', 'delivered rate']):
                reply = (
                    f"🎯 **Donation Completion Rate:**\n\n"
                    f"- **Fulfillment Rate:** **{completion_rate}%**\n"
                    f"- **Completed Deliveries:** {len(delivered)}\n"
                    f"- **In Progress / Active:** {len(active)}\n"
                    f"- **Cancelled:** {len(cancelled)}\n\n"
                    f"*(High completion rates give your donations priority matching with local verified NGOs!)*"
                )
            elif any(k in q for k in ['meal', 'meals', 'people fed', 'impact']):
                reply = (
                    f"👥 **Community Meal Impact:**\n\n"
                    f"Through your donations, an estimated **{total_meals} meals** have been delivered to local shelters and community kitchens!\n\n"
                    f"Every single plate shared makes an immediate difference."
                )
            elif any(k in q for k in ['tip', 'tips', 'improve', 'better', 'best practice']):
                reply = (
                    f"💡 **Top 3 Tips for Faster Donation Acceptance:**\n\n"
                    f"1. **Clear Photos:** Ensure photos clearly show the food in good lighting so YOLO AI auto-verifies it instantly.\n"
                    f"2. **Accurate Cooked Time:** Hot holding food should be donated within 4 hours; room temp within 5 hours for maximum safe edibility.\n"
                    f"3. **Clear Packaging:** Note if food is packed in trays, boxes, or requires transport containers."
                )
            elif any(k in q for k in ['top food', 'top dishes', 'dishes', 'what do i donate', 'types']):
                reply = (
                    f"🍲 **Your Top Donated Food Types:**\n\n"
                    f"- **Most Frequent Dishes:** {top_dishes_str}\n"
                    f"- Cooked meals and fresh staples have the highest claim speed from local NGOs."
                )
            elif any(k in q for k in ['waste', 'prevent', 'landfill', 'environment', 'co2']):
                reply = (
                    f"🌱 **Environmental Impact:**\n\n"
                    f"- **Food Diverted from Landfills:** **{total_kg} kg**\n"
                    f"- **Estimated CO₂ Saved:** **{co2_saved} kg CO₂e**\n"
                    f"- **Composted / Recycled Inflow:** {len(recycled)} batch(es)"
                )
            elif any(k in q for k in ['month', 'this month', 'recent', 'best month']):
                cur_month_str = now.strftime('%B %Y')
                reply = (
                    f"📅 **Donation Activity for {cur_month_str}:**\n\n"
                    f"- You have **{total_donations} total donation(s)** recorded in your account.\n"
                    f"- All active donations are matched in real-time with nearby NGOs and shelters."
                )
            else:
                reply = (
                    f"I'm here to help with your donation analytics! You have **{total_donations} donations** "
                    f"and provided **{total_meals} meals** (~{total_kg} kg) to date.\n\n"
                    f"You can ask about your **completion rate**, **top food types**, **waste prevented**, or **tips**!"
                )

        return jsonify({"success": True, "reply": reply}), 200

    except Exception as e:
        print("Error in donor_chat_ai:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/chat', methods=['POST'])
def admin_chat_ai():
    """
    Local Ollama LLM Admin Assistant Chatbot.
    Answers administrator queries regarding live database platform statistics,
    user profiles, donation histories, food edibility, and recycling streams.
    """
    try:
        data = request.json or {}
        user_message = (data.get('message') or data.get('question') or '').strip()
        if not user_message:
            return jsonify({"success": False, "message": "No query message provided."}), 400

        # 1. Fetch live ground-truth data from MongoDB
        users = list(users_collection.find({}, {'password': 0}))
        donations = list(donations_collection.find())
        
        # 2. Compute aggregated metrics
        donors = [u for u in users if u.get('role') == 'donor']
        ngos = [u for u in users if u.get('role') == 'ngo']
        pending_ngos = [u for u in users if u.get('role') == 'ngo' and not u.get('approved', False)]
        volunteers = [u for u in users if u.get('role') == 'volunteer']
        manufacturers = [u for u in users if u.get('role') == 'manufacturer']
        admins = [u for u in users if u.get('role') == 'admin']

        total_donations = len(donations)
        active_donations = len([d for d in donations if d.get('status') in ['Pending', 'Accepted', 'Assigned', 'In Transit']])
        delivered_donations = len([d for d in donations if d.get('status') == 'Delivered'])
        recycled_donations = len([d for d in donations if 'Recycled' in str(d.get('status')) or 'Manufacturer' in str(d.get('status'))])
        cancelled_donations = len([d for d in donations if d.get('status') == 'Cancelled'])

        meals_saved = 0
        total_waste_recycled_kg = 0.0

        for d in donations:
            status = d.get('status', '')
            items = d.get('items', [])
            for it in items:
                try:
                    qty = float(it.get('quantity', 0))
                except (ValueError, TypeError):
                    qty = 0.0
                edibility = it.get('edibility') or {}
                is_edible = edibility.get('is_edible', True)
                if status == 'Delivered' and is_edible:
                    meals_saved += int(qty)
                elif 'Recycled' in status or 'Manufacturer' in status or not is_edible:
                    total_waste_recycled_kg += qty

        # User summary lines
        user_lines = []
        for u in users:
            role = (u.get('role') or 'user').capitalize()
            uid_str = str(u['_id'])
            u_donations = [d for d in donations if str(d.get('donor_id')) == uid_str]
            is_approved = u.get('approved', True)
            approval_status = "Approved & Verified" if is_approved else "Pending Admin Approval"
            activity_str = ""
            if role == "Donor":
                activity_str = f" | {len(u_donations)} donations initiated"
            elif role == "Ngo":
                activity_str = f" | Verification: {approval_status}"
            elif role == "Volunteer":
                activity_str = " | Verification: Verified Field Delivery Volunteer"
            elif role == "Manufacturer":
                activity_str = " | Verification: Verified Waste Processing Partner"
            
            user_lines.append(
                f"- Name: {u.get('name', 'User')} | Role: {role} | Email: {u.get('email', '')} | Phone: {u.get('phone', 'N/A')}{activity_str}"
            )

        # Recent donations summary lines (up to 5)
        recent_don_lines = []
        for d in sorted(donations, key=lambda x: str(x.get('created_at', '')), reverse=True)[:5]:
            d_id = str(d.get('_id', ''))[-6:]
            donor_user = next((u for u in users if str(u['_id']) == str(d.get('donor_id'))), None)
            d_name = donor_user.get('name', 'Donor') if donor_user else 'Donor'
            item_names = [it.get('name', 'Item') for it in d.get('items', [])]
            items_str = ", ".join(item_names) if item_names else "Food"
            recent_don_lines.append(f"- #{d_id}: by {d_name} ({items_str}) - Status: {d.get('status', 'Pending')}")

        pending_ngo_text = f"{len(pending_ngos)} pending verification" if len(pending_ngos) > 0 else "None (0 pending; all registered NGOs are verified)"

        context_str = f"""=== LIVE PLATFORM STATISTICS ===
- Total Users: {len(users)} (Donors: {len(donors)}, NGOs: {len(ngos)}, Volunteers: {len(volunteers)}, Manufacturers: {len(manufacturers)}, Admins: {len(admins)})
- Pending NGO Verifications: {pending_ngo_text}
- Total Donations: {total_donations}
  * Active/Pending: {active_donations}
  * Delivered (Meals Saved): {delivered_donations} ({meals_saved} meals saved)
  * Recycled to Bio-Fertilizer: {recycled_donations} ({total_waste_recycled_kg} kg recycled)
  * Cancelled: {cancelled_donations}

=== REGISTERED USERS LIST ===
{chr(10).join(user_lines)}

=== RECENT DONATION ACTIVITIES ===
{chr(10).join(recent_don_lines)}
"""

        prompt = f"""You are the Jivahar Internal Admin Dashboard Assistant. You help the system administrator analyze platform operations, food donations, waste recycling metrics, and partner accounts based on the database summary below:

{context_str}

ADMIN QUESTION: {user_message}

INSTRUCTIONS:
- Answer accurately and concisely based on the metrics and accounts in the directory above.
- Mention role, platform status, and donation/recycling activity when asked about an account.
- Use clear bullet points and bold text. Keep your answer under 3-4 sentences."""

        reply = None
        try:
            # Query Ollama with 25s timeout and concise 140 tokens limit
            raw_reply = call_ollama_llm(prompt, format_json=False, timeout=25, max_tokens=140)
            if raw_reply and raw_reply.strip():
                clean_raw = raw_reply.strip()
                # Check for refusal heuristics
                if not any(r in clean_raw.lower() for r in ["i can't help", "i cannot help", "i'm sorry, but i can't"]):
                    reply = clean_raw
        except Exception as o_err:
            print("Ollama admin chatbot exception:", o_err)

        # Fallback intelligent rule-based generation if Ollama is slow/offline
        if not reply:
            q_lower = user_message.lower()
            if any(k in q_lower for k in ['stat', 'overview', 'summary', 'total', 'count', 'metric']):
                reply = (
                    f"**Platform Overview Statistics:**\n\n"
                    f"- **Total Registered Users:** {len(users)} ({len(donors)} Donors, {len(ngos)} NGOs, {len(volunteers)} Volunteers, {len(manufacturers)} Manufacturers, {len(admins)} Admin)\n"
                    f"- **Total Donations:** {total_donations} ({active_donations} Active, {delivered_donations} Delivered, {recycled_donations} Recycled, {cancelled_donations} Cancelled)\n"
                    f"- **Community Impact:** {meals_saved} meals saved for hungry communities\n"
                    f"- **Waste Diverted:** {total_waste_recycled_kg} kg organic waste sent for bio-fertilizer conversion\n"
                    f"- **Pending NGO Verifications:** {len(pending_ngos)}"
                )
            elif any(k in q_lower for k in ['donor', 'puneeth']):
                donor_names = ", ".join([f"**{d.get('name')}** ({d.get('email')}, {d.get('phone')})" for d in donors]) or "None"
                reply = (
                    f"**Donors Information:**\n\n"
                    f"- There are currently **{len(donors)} registered donor(s)**: {donor_names}.\n"
                    f"- Donors have initiated **{total_donations} donations** across the platform."
                )
            elif any(k in q_lower for k in ['ngo', 'nithin', 'pending']):
                pending_names = ", ".join([n.get('name') for n in pending_ngos]) or "None"
                reply = (
                    f"**NGO Partners Information:**\n\n"
                    f"- **Total Registered NGOs:** {len(ngos)}\n"
                    f"- **Pending Approvals:** {len(pending_ngos)} ({pending_names})\n"
                    f"- Verified NGOs can claim and distribute edible surplus food locally."
                )
            elif any(k in q_lower for k in ['recycle', 'waste', 'manufacturer', 'vaishnav', 'fertilizer']):
                reply = (
                    f"**Recycling & Manufacturer Information:**\n\n"
                    f"- **Recycled Food Waste:** **{total_waste_recycled_kg} kg** diverted from landfills.\n"
                    f"- **Recycled Consignments:** {recycled_donations} batches claimed by certified bio-fertilizer manufacturers.\n"
                    f"- **Active Manufacturers:** {len(manufacturers)} (e.g., Vaishnav - vaishnav@gmail.com)."
                )
            elif any(k in q_lower for k in ['volunteer', 'obedulla', 'delivery']):
                v_names = ", ".join([f"**{v.get('name')}** ({v.get('email')}, {v.get('phone')})" for v in volunteers]) or "None"
                reply = (
                    f"**Volunteer Delivery Network:**\n\n"
                    f"- **Total Volunteers:** {len(volunteers)} ({v_names})\n"
                    f"- Volunteers assist in transporting surplus edible food from donors to NGOs."
                )
            else:
                matched_user = None
                for u in users:
                    if u.get('name', '').lower() in q_lower or u.get('email', '').lower() in q_lower:
                        matched_user = u
                        break
                if matched_user:
                    reply = (
                        f"**User Record: {matched_user.get('name')}**\n\n"
                        f"- **Role:** {matched_user.get('role', 'user').upper()}\n"
                        f"- **Email:** {matched_user.get('email', 'N/A')}\n"
                        f"- **Phone:** {matched_user.get('phone', 'N/A')}\n"
                        f"- **Status:** {'Verified / Approved' if matched_user.get('approved', True) else 'Pending Verification'}"
                    )
                else:
                    reply = (
                        f"I have reviewed the live platform database. We currently have **{len(users)} registered users** "
                        f"and **{total_donations} donations** recorded. Let me know if you would like details on specific donors, "
                        f"NGO partners, recycling metrics, or individual user records."
                    )

        return jsonify({
            "success": True,
            "reply": reply,
            "model": OLLAMA_MODEL
        }), 200

    except Exception as e:
        print("Error in admin_chat_ai:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/volunteer/stats', methods=['GET'])
def get_volunteer_stats():
    """
    Get live KPI statistics for a volunteer courier:
    Active missions, available pool, completed runs, and total kg/meals delivered.
    """
    try:
        vol_name = request.args.get('volunteer_name', '').strip()
        vol_phone = request.args.get('volunteer_phone', '').strip()

        all_donations = list(donations_collection.find({}))
        
        active_missions = 0
        available_pool = 0
        completed_deliveries = 0
        total_kg = 0.0
        meals_saved = 0

        for d in all_donations:
            status = d.get('status', '')
            assigned_vol = str(d.get('volunteer') or '')
            assigned_phone = str(d.get('volunteer_phone') or '')

            is_my_task = False
            if vol_name and (vol_name.lower() in assigned_vol.lower()):
                is_my_task = True
            elif vol_phone and (vol_phone in assigned_phone):
                is_my_task = True

            # Active missions: In Transit, Picked Up, or Assigned to this volunteer
            if status in ['Picked Up', 'In Transit', 'Assigned']:
                if is_my_task or not vol_name:
                    active_missions += 1

            # Available pool: Accepted by NGO and waiting for courier pickup
            elif status in ['Accepted', 'Ready for Pickup']:
                available_pool += 1

            # Completed deliveries
            elif status == 'Delivered':
                if is_my_task or not vol_name:
                    completed_deliveries += 1
                    for item in d.get('items', []):
                        qty = float(item.get('quantity') or 0)
                        unit = str(item.get('unit') or '').lower()
                        if 'kg' in unit:
                            total_kg += qty
                            meals_saved += qty * 2.5
                        else:
                            total_kg += qty * 0.4
                            meals_saved += qty

        return jsonify({
            "success": True,
            "stats": {
                "active_missions": active_missions,
                "available_pool": available_pool,
                "completed_deliveries": completed_deliveries,
                "total_kg_rescued": round(total_kg, 1),
                "meals_saved": int(meals_saved)
            }
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/volunteer/chat', methods=['POST'])
@app.route('/volunteer/chat', methods=['POST'])
def volunteer_chat_ai():
    """
    Volunteer Courier AI Assistant powered by Ollama LLM.
    Answers route questions, next pickup location, food safety transport rules, and delivery stats.
    """
    try:
        data = request.json or {}
        user_message = data.get('message', '').strip()
        vol_name = data.get('vol_name', 'Volunteer Courier')
        vol_id = data.get('vol_id', '')

        if not user_message:
            return jsonify({"success": False, "message": "Message is required"}), 400

        # Retrieve volunteer's active deliveries
        q_or = [{"volunteer": vol_name}]
        if vol_id:
            q_or.append({"volunteer_id": vol_id})
        active_tasks = list(donations_collection.find({"$or": q_or, "status": {"$in": ["Accepted", "Picked Up", "In Transit"]}}))
        completed_tasks = list(donations_collection.find({"$or": q_or, "status": "Delivered"}))

        task_summaries = []
        for t in active_tasks:
            items_str = ", ".join([f"{it.get('name')} ({it.get('quantity')} {it.get('unit')})" for it in t.get('items', [])])
            pickup = t.get('pickup_details', {}).get('address') or t.get('pickup_location', {}).get('address', 'Local pickup point')
            ngo = t.get('assigned_ngo', {}).get('name', 'Partner Shelter')
            task_summaries.append(f"Mission #{str(t['_id'])[-6:].upper()}: {items_str} | Pickup: {pickup} | Drop: {ngo} | Status: {t.get('status')}")

        active_context = "\n".join(task_summaries) if task_summaries else "No active missions currently assigned."

        system_prompt = (
            f"You are the Jivahar Courier Navigation & Mission Assistant. You help volunteer courier '{vol_name}' "
            f"with their food rescue dispatch tasks, GPS pickups, doorstep handovers, and food safety transit rules.\n\n"
            f"Volunteer Status:\n"
            f"- Active Pickups: {len(active_tasks)}\n"
            f"- Completed Deliveries: {len(completed_tasks)}\n"
            f"- Current Active Missions:\n{active_context}\n\n"
            f"Always provide practical, supportive, and clear instructions. Keep responses concise (2-4 sentences or clean bullet points). "
            f"If asked about food safety, remind them to keep hot cooked food covered in insulated thermal containers and complete handover within the safe shelf window."
        )

        ollama_reply = call_ollama_llm(
            f"{system_prompt}\n\nVolunteer asks: {user_message}\nAssistant:",
            timeout=8,
            max_tokens=180
        )

        reply = ollama_reply
        if not reply or len(reply.strip()) < 5:
            msg_lower = user_message.lower()
            if "next" in msg_lower or "pickup" in msg_lower or "where" in msg_lower:
                if active_tasks:
                    first = active_tasks[0]
                    p_addr = first.get('pickup_details', {}).get('address', 'Local donor point')
                    n_name = first.get('assigned_ngo', {}).get('name', 'Partner NGO')
                    reply = f"📍 **Next Pickup:**\n\n• **Pickup Address:** {p_addr}\n• **Drop Destination:** {n_name}\n• **Status:** {first.get('status', 'Ready')}\n\nTap **'Start Pickup'** once you arrive at the donor's location!"
                else:
                    reply = "You do not have any pending pickups assigned right now! Check the **'Available Nearby Pickups'** tab to claim a new mission."
            elif "completed" in msg_lower or "how many" in msg_lower:
                reply = f"🎉 You have successfully completed **{len(completed_tasks)} delivery missions** for Jivahar community shelters! Thank you for your service."
            elif "safety" in msg_lower or "rule" in msg_lower:
                reply = "🛡️ **Food Safety Transit Rules:**\n\n1. Ensure food containers remain tightly sealed during transit.\n2. Transport hot cooked meals immediately within the 3-5 hour shelf life window.\n3. Verify freshness with donor before loading onto your vehicle.\n4. Call receiving NGO 10 minutes prior to arrival."
            else:
                reply = f"Hello {vol_name}! 👋 You currently have **{len(active_tasks)} active mission(s)** and **{len(completed_tasks)} completed delivery(s)**. How can I assist with your route today?"

        return jsonify({
            "success": True,
            "reply": reply,
            "model": OLLAMA_MODEL
        }), 200

    except Exception as e:
        print("Error in volunteer_chat_ai:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/update-status/<donation_id>', methods=['POST'])
def update_donation_status(donation_id):
    try:
        from bson.objectid import ObjectId
        data = request.json or {}
        new_status = data.get('status')
        volunteer_name = data.get('volunteer_name', 'Assigned Volunteer')
        volunteer_phone = data.get('volunteer_phone', '')
        volunteer_id = data.get('volunteer_id', '')
        volunteer_vehicle = data.get('volunteer_vehicle', '')

        if not new_status:
            return jsonify({"success": False, "message": "Status is required"}), 400

        don_id = ObjectId(donation_id) if (len(str(donation_id)) == 24 and ObjectId.is_valid(str(donation_id))) else str(donation_id)
        existing_don = donations_collection.find_one({"_id": don_id})

        # Concurrency & race condition check: If another volunteer already claimed this mission
        if new_status in ['In Transit', 'Picked Up']:
            if existing_don:
                current_vol = existing_don.get('volunteer')
                current_status = existing_don.get('status')
                current_assignment = existing_don.get('assignment_status')
                if (current_status in ['In Transit', 'Picked Up', 'Delivered'] or current_assignment == 'Assigned to Volunteer') and current_vol and current_vol != volunteer_name:
                    return jsonify({
                        "success": False,
                        "message": f"This assignment has already been taken by {current_vol}. Please choose another available task!"
                    }), 409

        now_iso = datetime.now(timezone.utc).isoformat()
        assignment_status = "Assigned to Volunteer" if new_status == 'In Transit' else ("In Progress" if new_status == 'Picked Up' else ("Completed & Delivered" if new_status == 'Delivered' else "Pending"))

        update_data = {
            "status": new_status,
            "assignment_status": assignment_status,
            "volunteer": volunteer_name,
            "volunteer_phone": volunteer_phone,
            "updated_at": now_iso
        }
        if volunteer_id:
            update_data["volunteer_id"] = str(volunteer_id)
        if volunteer_vehicle:
            update_data["volunteer_vehicle"] = volunteer_vehicle
        if new_status == 'In Transit' and not (existing_don and existing_don.get('assigned_at')):
            update_data["assigned_at"] = now_iso

        result = donations_collection.update_one(
            {"_id": don_id},
            {"$set": update_data}
        )

        if result.modified_count == 1 or result.matched_count == 1:
            # Record assignment transaction into volunteer_assignments collection
            try:
                ngo_info = existing_don.get('assigned_ngo', {}) if existing_don else {}
                ngo_id_val = ngo_info.get('id')
                ngo_name_val = ngo_info.get('name')
                
                volunteer_assignments_col.insert_one({
                    "donation_id": str(don_id),
                    "ngo_id": str(ngo_id_val) if ngo_id_val else None,
                    "ngo_name": ngo_name_val,
                    "volunteer_id": str(volunteer_id) if volunteer_id else None,
                    "volunteer_name": volunteer_name,
                    "volunteer_phone": volunteer_phone,
                    "assignment_status": assignment_status,
                    "assigned_at": now_iso,
                    "accepted_at": now_iso
                })

                # Mark volunteer notifications for this donation as Claimed
                volunteer_notifications_col.update_many(
                    {"donation_id": str(don_id)},
                    {"$set": {"status": "Claimed", "claimed_by": volunteer_name}}
                )
                print(f"[VOLUNTEER CLAIM] Assignment for Donation #{str(don_id)[-6:].upper()} accepted by volunteer '{volunteer_name}'")
            except Exception as assign_err:
                print("Notice logging volunteer assignment:", assign_err)

            return jsonify({
                "success": True,
                "message": f"Donation status updated to '{new_status}' successfully!",
                "status": new_status,
                "assignment_status": assignment_status
            }), 200
        else:
            return jsonify({"success": False, "message": "Donation record not found."}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/all', methods=['GET'])
def get_all_donations():
    try:
        ngo_id_filter = request.args.get('ngo_id')
        donations = list(donations_collection.find().sort("created_at", -1))
        filtered_donations = []
        for d in donations:
            evaluate_cascade_status(d)
            d['_id'] = str(d['_id'])
            if 'donor_id' in d:
                d['donor_id'] = str(d['donor_id'])
            if 'created_at' in d and hasattr(d['created_at'], 'isoformat'):
                d['created_at'] = d['created_at'].isoformat()
            
            # Ensure rejected_by is cleanly populated as string array
            rejected_by = [str(r) for r in d.get('rejected_by', [])]
            d['rejected_by'] = rejected_by

            # If an NGO ID is specified, filter out donations that this NGO has passed or rejected
            if ngo_id_filter and (str(ngo_id_filter) in rejected_by or any(h.get('action') == 'ngo_rejected' and str(h.get('ngo_id')) == str(ngo_id_filter) for h in d.get('notification_cascade', {}).get('history', []))):
                continue
            
            filtered_donations.append(d)

        return jsonify({"success": True, "donations": filtered_donations}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/accept/<donation_id>', methods=['POST'])
def accept_donation_by_ngo(donation_id):
    try:
        from bson.objectid import ObjectId
        data = request.json or {}
        ngo_id = data.get('ngo_id')
        ngo_name = data.get('ngo_name', 'NGO')
        ngo_phone = data.get('ngo_phone', '')

        don_id = ObjectId(donation_id) if len(donation_id) == 24 else donation_id
        donation = donations_collection.find_one({"_id": don_id})

        if not donation:
            return jsonify({"success": False, "message": "Donation not found"}), 404

        if donation.get('status') == 'Cancelled':
            return jsonify({"success": False, "message": "Cannot accept a cancelled donation."}), 400

        if donation.get('status') in ['Directed to Manufacturer (Perished / Microbial Growth Exceeded)', 'Recycled / Manufacturer Intake'] or donation.get('auto_locked_perished'):
            return jsonify({
                "success": False, 
                "message": "Consignment Auto-Locked: Safe consumption window has elapsed based on Arrhenius microbial growth model. This food consignment is no longer safe for human consumption and has been routed to Bio-Fertilizer."
            }), 400

        now = datetime.now(timezone.utc)
        donations_collection.update_one(
            {"_id": don_id},
            {"$set": {
                "status": "Accepted",
                "assignment_status": "Waiting for Volunteer Pickup",
                "assigned_ngo": {
                    "id": str(ngo_id),
                    "name": ngo_name,
                    "phone": ngo_phone,
                    "accepted_at": now.isoformat()
                }
            }}
        )

        # NGO-Based Volunteer Notification: Identify volunteers registered under this NGO
        volunteers_cursor = users_collection.find({
            "role": {"$regex": "^volunteer$", "$options": "i"},
            "selected_ngo_id": str(ngo_id)
        })
        ngo_volunteers = list(volunteers_cursor)

        # Construct structured notification payload
        items = donation.get('items', [])
        food_types = donation.get('food_type') or (", ".join([it.get('name', 'Food Consignment') for it in items]) if items else "Surplus Food Package")
        total_quantity = sum(float(it.get('quantity', 0)) for it in items) if items else 0
        if total_quantity > 0:
            unit_str = items[0].get('unit', 'plates') if items else 'plates'
            qty_val = int(total_quantity) if float(total_quantity).is_integer() else total_quantity
            quantity_str = f"{qty_val} {unit_str}"
        else:
            quantity_str = donation.get('quantity') or "Surplus Quantity"
        donor_name = donation.get('pickup_details', {}).get('contact_name') or donation.get('donor_name') or "Verified Community Donor"
        pickup_loc = donation.get('pickup_location', {}).get('address') or donation.get('pickup_details', {}).get('address') or "Donor Pickup Address"
        pickup_instructions = donation.get('pickup_instructions') or donation.get('pickup_details', {}).get('instructions') or donation.get('pickup_details', {}).get('note') or "Please collect food promptly and handle with care."

        notif_docs = []
        for v in ngo_volunteers:
            notif_docs.append({
                "donation_id": str(don_id),
                "ngo_id": str(ngo_id),
                "ngo_name": ngo_name,
                "volunteer_id": str(v['_id']),
                "volunteer_name": v.get('name', 'Volunteer'),
                "food_type": food_types,
                "quantity": quantity_str,
                "donor_name": donor_name,
                "pickup_location": pickup_loc,
                "pickup_instructions": pickup_instructions,
                "acceptance_time": now.isoformat(),
                "status": "Waiting for Volunteer Pickup",
                "read": False,
                "created_at": now.isoformat()
            })

        if notif_docs:
            volunteer_notifications_col.insert_many(notif_docs)
            print(f"[NGO DISPATCH] Notified {len(notif_docs)} volunteer(s) affiliated with '{ngo_name}' for Donation #{str(don_id)[-6:].upper()}")

        return jsonify({
            "success": True,
            "message": f"Donation successfully accepted by {ngo_name}! {len(ngo_volunteers)} affiliated volunteer(s) notified for pickup.",
            "notified_volunteers_count": len(ngo_volunteers)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/volunteer/notifications', methods=['GET'])
def get_volunteer_notifications():
    """Retrieve notifications for a volunteer courier"""
    try:
        vol_id = request.args.get('volunteer_id')
        vol_name = request.args.get('volunteer_name')
        query = {}
        if vol_id:
            query["volunteer_id"] = str(vol_id)
        elif vol_name:
            query["volunteer_name"] = {"$regex": f"^{re.escape(vol_name)}$", "$options": "i"}
        
        notifs = list(volunteer_notifications_col.find(query).sort("created_at", -1).limit(40))
        for n in notifs:
            n['_id'] = str(n['_id'])
        return jsonify({"success": True, "notifications": notifs}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/volunteer/notifications/mark-read', methods=['POST'])
def mark_volunteer_notifications_read():
    """Mark volunteer notifications as read"""
    try:
        from bson.objectid import ObjectId
        data = request.json or {}
        notif_id = data.get('notification_id')
        vol_id = data.get('volunteer_id')

        if notif_id:
            q = {"_id": ObjectId(notif_id) if ObjectId.is_valid(notif_id) else notif_id}
            volunteer_notifications_col.update_one(q, {"$set": {"read": True}})
        elif vol_id:
            volunteer_notifications_col.update_many({"volunteer_id": str(vol_id)}, {"$set": {"read": True}})

        return jsonify({"success": True, "message": "Notification marked read"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/donations/reject/<donation_id>', methods=['POST'])
def reject_donation_by_ngo(donation_id):
    try:
        from bson.objectid import ObjectId
        data = request.json or {}
        ngo_id = data.get('ngo_id')
        reason = data.get('reason', 'Passed to next NGO')

        don_id = ObjectId(donation_id) if (len(str(donation_id)) == 24 and ObjectId.is_valid(str(donation_id))) else str(donation_id)
        donation = donations_collection.find_one({"_id": don_id})

        if not donation:
            return jsonify({"success": False, "message": "Donation not found"}), 404

        cascade = donation.get('notification_cascade', {})
        ordered_ngos = cascade.get('ordered_ngos', [])

        # If ordered_ngos is missing, construct from approved NGOs
        if not ordered_ngos:
            donor_lat = donation.get('pickup_location', {}).get('latitude') or donation.get('pickup_details', {}).get('lat')
            donor_lng = donation.get('pickup_location', {}).get('longitude') or donation.get('pickup_details', {}).get('lng')
            approved_ngos = list(users_collection.find({"role": "ngo", "approved": True}))
            idx = 0
            for ngo in approved_ngos:
                idx += 1
                n_lat = ngo.get('lat') or ngo.get('location', {}).get('latitude') or (15.1511 + idx * 0.005)
                n_lng = ngo.get('lng') or ngo.get('location', {}).get('longitude') or (76.9062 + idx * 0.005)
                d_km = calculate_distance_km(donor_lat or 15.1511, donor_lng or 76.9062, n_lat, n_lng)
                ordered_ngos.append({
                    "id": str(ngo.get('_id')),
                    "name": ngo.get('name', 'Registered NGO'),
                    "email": ngo.get('email', ''),
                    "phone": ngo.get('phone', ''),
                    "distance_km": round(d_km, 2)
                })
            ordered_ngos.sort(key=lambda x: x['distance_km'])

        rejected_by = [str(r) for r in donation.get('rejected_by', [])]
        if ngo_id and str(ngo_id) not in rejected_by:
            rejected_by.append(str(ngo_id))

        # Find the next nearest NGO from ordered_ngos that has NOT rejected
        next_ngo = None
        for cand in ordered_ngos:
            if str(cand.get('id')) not in rejected_by:
                next_ngo = cand
                break

        # Check if all approved registered NGOs in DB have passed/rejected
        approved_ngos = list(users_collection.find({"role": "ngo", "approved": True}))
        approved_ids = {str(n['_id']) for n in approved_ngos}
        is_all_exhausted = (next_ngo is None) or (len(approved_ids) > 0 and approved_ids.issubset(set(rejected_by)))

        now_str = datetime.now(timezone.utc).isoformat()
        history = cascade.get('history', [])
        history.append({
            "action": "ngo_rejected",
            "ngo_id": str(ngo_id) if ngo_id else '',
            "reason": reason,
            "timestamp": now_str
        })

        if next_ngo and not is_all_exhausted:
            currently_notified = [next_ngo]
            next_tier = 1 if next_ngo['distance_km'] <= 15.0 else 2
            next_radius = f"{next_ngo['distance_km']} km"
            history.append({
                "action": "cascaded_to_next_nearest",
                "notified_at": now_str,
                "ngo": next_ngo,
                "reason": f"Sequentially cascaded after rejection by previous NGO ({reason})"
            })
            msg = f"Donation passed and sequentially routed to next nearest NGO: {next_ngo['name']} ({next_ngo['distance_km']} km away)."

            update_ops = {
                "$set": {
                    "notification_cascade.ordered_ngos": ordered_ngos,
                    "notification_cascade.currently_notified": currently_notified,
                    "notification_cascade.active_tier": next_tier,
                    "notification_cascade.active_radius": next_radius,
                    "notification_cascade.history": history,
                    "rejected_by": rejected_by
                }
            }
            donations_collection.update_one({"_id": don_id}, update_ops)

            return jsonify({
                "success": True,
                "message": msg,
                "next_ngo": next_ngo,
                "currently_notified": currently_notified,
                "redirected_to_manufacturer": False
            }), 200
        else:
            # All registered NGOs have passed or ordered list exhausted!
            history.append({
                "action": "all_ngos_rejected",
                "timestamp": now_str,
                "reason": "All registered NGOs have reviewed and passed on this donation."
            })
            update_ops = {
                "$set": {
                    "notification_cascade.ordered_ngos": ordered_ngos,
                    "notification_cascade.currently_notified": [],
                    "notification_cascade.history": history,
                    "rejected_by": rejected_by
                }
            }
            donations_collection.update_one({"_id": don_id}, update_ops)

            # Trigger automatic routing to Fertilizer Manufacturer
            redirect_donation_to_manufacturer(don_id, reason="All registered NGOs have reviewed and passed on this donation.")

            # Look up the updated donation with nearest_manufacturer
            updated_d = donations_collection.find_one({"_id": don_id}) or {}
            nearest_mfg = updated_d.get('nearest_manufacturer') or updated_d.get('assigned_manufacturer')
            mfg_name = nearest_mfg.get('name', 'Fertilizer Manufacturer') if nearest_mfg else 'Fertilizer Manufacturer'
            mfg_dist = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""

            msg = f"Every registered NGO has passed on this donation. It has been automatically routed to nearest Fertilizer Manufacturer: {mfg_name}{mfg_dist} for bio-compost recycling."
            return jsonify({
                "success": True,
                "message": msg,
                "next_ngo": None,
                "currently_notified": [],
                "nearest_manufacturer": nearest_mfg,
                "redirected_to_manufacturer": True,
                "status": "Directed to Manufacturer (All NGOs Passed)"
            }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/ngos', methods=['GET'])
def get_registered_ngos():
    try:
        ngos = list(users_collection.find({"role": {"$regex": "^ngo$", "$options": "i"}, "approved": True}).sort("name", 1))
        for ngo in ngos:
            ngo.pop('password', None)
            ngo['_id'] = str(ngo['_id'])
        return jsonify({
            "success": True,
            "ngos": ngos
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturers', methods=['GET'])
def get_registered_manufacturers():
    """
    List registered fertilizer manufacturers.
    If 'lat' and 'lng' query params are provided, calculates proximity distance from provided coordinates
    and returns manufacturers sorted nearest first, including 'nearest_manufacturer'.
    """
    try:
        lat = request.args.get('lat')
        lng = request.args.get('lng')

        donor_lat = float(lat) if lat is not None and lat != '' else None
        donor_lng = float(lng) if lng is not None and lng != '' else None

        nearest_mfg, ordered_mfgs = find_nearest_manufacturer(donor_lat, donor_lng)

        return jsonify({
            "success": True,
            "nearest_manufacturer": nearest_mfg,
            "manufacturers": ordered_mfgs
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

# ==========================================================
# Manufacturer & Fertilizer Recycling Collections & APIs
# ==========================================================
mfg_batches_col = db['manufacturer_batches']
mfg_inventory_col = db['manufacturer_inventory']
waste_intake_col = db['waste_intakes']
fertilizer_orders_col = db['fertilizer_orders']
mfg_notifications_col = db['manufacturer_notifications']

def sync_existing_non_edible_donations():
    """Sync any existing non-edible donations into waste intake and notify manufacturer in real-time"""
    try:
        donations = list(donations_collection.find())
        for d in donations:
            don_id_str = str(d['_id'])
            items = d.get('items', [])
            non_edible_items = []
            for item in items:
                edibility = item.get('edibility')
                is_edible = True
                if isinstance(edibility, dict):
                    is_edible = edibility.get('is_edible', True)
                elif edibility is False:
                    is_edible = False
                if not is_edible:
                    non_edible_items.append(item)
                    
            if non_edible_items:
                existing = waste_intake_col.find_one({"donation_id": don_id_str})
                if not existing:
                    total_qty = sum(float(it.get('quantity', 0)) for it in non_edible_items)
                    names = [it.get('name', 'Cooked Food') for it in non_edible_items]
                    reasons = "; ".join([it.get('edibility', {}).get('reason', '') for it in non_edible_items if isinstance(it.get('edibility'), dict) and it.get('edibility', {}).get('reason')])
                    unit = non_edible_items[0].get('unit', 'kg')
                    loc = d.get('pickup_location', {}).get('address') or d.get('pickup_details', {}).get('address') or 'Bengaluru Central'
                    
                    created_at_val = d.get('created_at')
                    if isinstance(created_at_val, datetime):
                        created_at_str = created_at_val.isoformat()
                    else:
                        created_at_str = str(created_at_val or datetime.now(timezone.utc).isoformat())

                    p_loc = d.get('pickup_location') or d.get('pickup_details') or {}
                    donor_lat = p_loc.get('latitude') or p_loc.get('lat')
                    donor_lng = p_loc.get('longitude') or p_loc.get('lng')
                    nearest_mfg, ordered_mfgs = find_nearest_manufacturer(donor_lat, donor_lng)
                    mfg_dist_str = f" ({nearest_mfg['distance_km']} km away)" if nearest_mfg and nearest_mfg.get('distance_km') is not None else ""
                    mfg_name_str = nearest_mfg.get('name') if nearest_mfg else "Certified Bio-Fertilizer Plant"

                    waste_doc = {
                        "source": f"Donor Donation #{don_id_str[-6:].upper()}",
                        "source_type": "Surplus Inedible Food Donation",
                        "donation_id": don_id_str,
                        "donor_id": str(d.get('donor_id', '')),
                        "waste_type": f"Inedible {', '.join(names)}",
                        "quantity_kg": total_qty,
                        "unit": unit,
                        "moisture_level": "Medium (55%)",
                        "shelf_life_note": reasons or "Exceeded safe consumption shelf life (AI evaluated)",
                        "location": loc,
                        "target_manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                        "target_manufacturer_name": mfg_name_str,
                        "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                        "status": "Available",
                        "created_at": created_at_str
                    }
                    waste_intake_col.insert_one(waste_doc)

                    # Create Notification targeted to nearest manufacturer
                    mfg_notifications_col.insert_one({
                        "title": f"New Inedible Food Consignment - Nearest Facility{mfg_dist_str}",
                        "message": f"{total_qty} {unit} of {', '.join(names)} flagged as inedible. As the closest bio-recycling facility{mfg_dist_str}, your plant ({mfg_name_str}) has been notified for organic compost recovery.",
                        "source": waste_doc['source'],
                        "location": loc,
                        "waste_type": waste_doc['waste_type'],
                        "quantity_kg": total_qty,
                        "unit": unit,
                        "donation_id": don_id_str,
                        "manufacturer_id": nearest_mfg.get('id') if nearest_mfg else None,
                        "manufacturer_name": mfg_name_str,
                        "distance_km": nearest_mfg.get('distance_km') if nearest_mfg else None,
                        "read": False,
                        "priority": "HIGH",
                        "created_at": created_at_str
                    })
    except Exception as e:
        print("Notice syncing non-edible donations:", e)

# One-time sync of any un-routed non-edible donations
sync_existing_non_edible_donations()

@app.route('/api/manufacturer/stats', methods=['GET'])
def get_manufacturer_stats():
    """Retrieve real-time operational KPIs for the Fertilizer Manufacturer"""
    try:
        total_waste = 0
        for w in waste_intake_col.find():
            total_waste += float(w.get('quantity_kg', 0))
            
        active_batches = mfg_batches_col.count_documents({"stage": {"$ne": "Completed"}})
        
        total_fertilizer = 0
        for p in mfg_inventory_col.find():
            total_fertilizer += float(p.get('stock_kg', 0))
            
        carbon_offset = round(total_waste * 1.5, 1) # ~1.5 kg CO2e saved per kg waste diverted from landfill
        
        return jsonify({
            "success": True,
            "total_waste_kg": round(total_waste, 1),
            "active_batches": active_batches,
            "ready_fertilizer_kg": round(total_fertilizer, 1),
            "carbon_offset_kg": carbon_offset
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/waste-inflow', methods=['GET'])
def get_waste_inflow():
    """List real-time incoming organic waste streams"""
    try:
        streams = list(waste_intake_col.find().sort("created_at", -1))
        for s in streams:
            s['_id'] = str(s['_id'])
        return jsonify({"success": True, "waste_streams": streams}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/notifications', methods=['GET'])
def get_manufacturer_notifications():
    """Get real-time notification alerts for manufacturer, prioritizing notifications for the specific facility"""
    try:
        mfg_id = request.args.get('manufacturer_id')
        query = {}
        if mfg_id:
            query = {
                "$or": [
                    {"manufacturer_id": str(mfg_id)},
                    {"manufacturer_id": None},
                    {"manufacturer_id": {"$exists": False}}
                ]
            }

        notifs = list(mfg_notifications_col.find(query).sort("created_at", -1))
        unread_count = 0
        for n in notifs:
            n['_id'] = str(n['_id'])
            if not n.get('read', False):
                unread_count += 1
        return jsonify({
            "success": True,
            "notifications": notifs,
            "unread_count": unread_count
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/notifications/mark-read', methods=['POST'])
def mark_manufacturer_notifications_read():
    """Mark all manufacturer notifications as read"""
    try:
        mfg_notifications_col.update_many({}, {"$set": {"read": True}})
        return jsonify({"success": True, "message": "All notifications marked as read"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/waste-inflow/claim', methods=['POST'])
def claim_waste_stream():
    """Claim an organic waste stream for composting intake"""
    try:
        data = request.json or {}
        stream_id = data.get('stream_id')
        if not stream_id:
            return jsonify({"success": False, "message": "Missing stream_id"}), 400
            
        intake = waste_intake_col.find_one({"_id": ObjectId(stream_id)})
        if not intake:
            return jsonify({"success": False, "message": "Consignment not found"}), 404

        waste_intake_col.update_one(
            {"_id": ObjectId(stream_id)},
            {"$set": {"status": "Claimed for Processing"}}
        )

        don_id = intake.get('donation_id')
        if don_id:
            try:
                donations_collection.update_one(
                    {"_id": ObjectId(don_id)},
                    {"$set": {"status": "Recycled / Manufacturer Intake"}}
                )
            except Exception:
                pass
            
        return jsonify({"success": True, "message": "Waste consignment successfully claimed!"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/waste-inflow/log', methods=['POST'])
def log_waste_intake():
    """Manually log a newly arrived organic waste delivery"""
    try:
        data = request.json or {}
        source = (data.get('source') or 'Local Vendor').strip()
        waste_type = (data.get('waste_type') or 'Mixed Organic Waste').strip()
        quantity_kg = float(data.get('quantity_kg') or 100)
        moisture = data.get('moisture_level', 'Medium (55%)')
        location = (data.get('location') or 'Facility Gate').strip()
        note = (data.get('shelf_life_note') or 'Organic leftovers diverted for bio-fertilizer production').strip()
        
        doc = {
            "source": source,
            "source_type": "Direct Consignment",
            "waste_type": waste_type,
            "quantity_kg": quantity_kg,
            "moisture_level": moisture,
            "shelf_life_note": note,
            "location": location,
            "status": "Available",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        res = waste_intake_col.insert_one(doc)
        doc['_id'] = str(res.inserted_id)
        return jsonify({"success": True, "message": "Consignment logged successfully!", "consignment": doc}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/batches', methods=['GET', 'POST'])
def handle_batches():
    """Retrieve or create composting / bio-fermentation batches"""
    try:
        if request.method == 'POST':
            data = request.json or {}
            product_name = (data.get('product_name') or 'Enriched Bio-Compost').strip()
            input_waste = (data.get('input_waste') or 'Mixed Organic Food Waste').strip()
            weight_kg = float(data.get('weight_kg') or 500)
            inoculant = (data.get('inoculant') or 'Trichoderma & EM Consortium').strip()
            total_days = int(data.get('day_total') or 28)
            
            # Generate batch code
            count = mfg_batches_col.count_documents({}) + 101
            batch_code = f"BATCH-JIV-{count}"
            
            new_batch = {
                "batch_code": batch_code,
                "product_name": product_name,
                "input_waste": input_waste,
                "weight_kg": weight_kg,
                "stage": "Shredding",
                "day_current": 1,
                "day_total": total_days,
                "temperature_c": 30,
                "moisture_pct": 55,
                "inoculant": inoculant,
                "status": "In Progress",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            res = mfg_batches_col.insert_one(new_batch)
            new_batch['_id'] = str(res.inserted_id)
            return jsonify({"success": True, "message": "New composting batch initiated!", "batch": new_batch}), 201
            
        batches = list(mfg_batches_col.find().sort("created_at", -1))
        for b in batches:
            b['_id'] = str(b['_id'])
        return jsonify({"success": True, "batches": batches}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/batches/<batch_id>/stage', methods=['PUT'])
def update_batch_stage(batch_id):
    """Advance or update the composting stage of a batch"""
    try:
        data = request.json or {}
        new_stage = data.get('stage')
        if not new_stage:
            return jsonify({"success": False, "message": "Missing stage"}), 400
            
        update_fields = {"stage": new_stage}
        if new_stage == "Active Composting":
            update_fields["temperature_c"] = 55
            update_fields["day_current"] = 12
        elif new_stage == "Curing":
            update_fields["temperature_c"] = 38
            update_fields["day_current"] = 22
        elif new_stage == "Completed":
            update_fields["temperature_c"] = 26
            update_fields["day_current"] = 28
            update_fields["status"] = "Completed"
            update_fields["lab_cert"] = f"FCO-CERT-{batch_id[-4:].upper()}"
            update_fields["npk_ratio"] = "3.6 - 2.1 - 2.4"
            
        mfg_batches_col.update_one({"_id": ObjectId(batch_id)}, {"$set": update_fields})
        return jsonify({"success": True, "message": f"Batch moved to {new_stage}!"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/inventory', methods=['GET', 'POST'])
def handle_inventory():
    """Retrieve or add finished bio-fertilizer inventory"""
    try:
        if request.method == 'POST':
            data = request.json or {}
            name = (data.get('name') or 'Bio-Compost').strip()
            cat = (data.get('category') or 'Solid Fertilizer').strip()
            stock_kg = float(data.get('stock_kg') or 500)
            packaging = (data.get('packaging') or '50 kg Bags').strip()
            price = float(data.get('price_inr') or 400)
            npk = (data.get('npk_ratio') or '3.5 - 2.0 - 2.2').strip()
            
            prod = {
                "name": name,
                "category": cat,
                "stock_kg": stock_kg,
                "packaging": packaging,
                "price_inr": price,
                "unit": "per bag",
                "npk_ratio": npk,
                "ph_level": 7.1,
                "moisture_pct": 20,
                "lab_status": "FCO Certified Grade A",
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            res = mfg_inventory_col.insert_one(prod)
            prod['_id'] = str(res.inserted_id)
            return jsonify({"success": True, "message": "Product added to inventory!", "product": prod}), 201
            
        prods = list(mfg_inventory_col.find())
        for p in prods:
            p['_id'] = str(p['_id'])
        return jsonify({"success": True, "inventory": prods}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/orders', methods=['GET', 'POST'])
def handle_orders():
    """Retrieve or create farmer orders for bio-fertilizer"""
    try:
        if request.method == 'POST':
            data = request.json or {}
            buyer = (data.get('buyer_name') or 'Farmer').strip()
            phone = (data.get('contact_phone') or '+91 98000 00000').strip()
            loc = (data.get('location') or 'Local Farm').strip()
            item = (data.get('item_name') or 'Bio-Compost').strip()
            qty = (data.get('quantity') or '500 kg').strip()
            amt = float(data.get('amount_inr') or 4500)
            
            order_id = f"ORD-AGRI-{fertilizer_orders_col.count_documents({}) + 804}"
            order = {
                "order_id": order_id,
                "buyer_name": buyer,
                "contact_phone": phone,
                "location": loc,
                "item_name": item,
                "quantity": qty,
                "amount_inr": amt,
                "status": "Approved",
                "date": datetime.now(timezone.utc).strftime("%d %b %Y")
            }
            res = fertilizer_orders_col.insert_one(order)
            order['_id'] = str(res.inserted_id)
            return jsonify({"success": True, "message": "Order created successfully!", "order": order}), 201
            
        orders = list(fertilizer_orders_col.find().sort("date", -1))
        for o in orders:
            o['_id'] = str(o['_id'])
        return jsonify({"success": True, "orders": orders}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/manufacturer/orders/<order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """Update order fulfillment status (Approved -> Dispatched -> Delivered)"""
    try:
        data = request.json or {}
        new_status = data.get('status')
        if not new_status:
            return jsonify({"success": False, "message": "Missing status"}), 400
            
        fertilizer_orders_col.update_one({"_id": ObjectId(order_id)}, {"$set": {"status": new_status}})
        return jsonify({"success": True, "message": f"Order status updated to {new_status}!"}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/ai/compost-recommendation', methods=['POST'])
def ai_compost_recommendation():
    """
    Ollama AI Composting Specialist formulation recommendation
    given organic waste mix, quantity, and moisture level.
    """
    try:
        data = request.json or {}
        waste_type = (data.get('waste_type') or 'Cooked Food & Vegetable Scraps').strip()
        weight_kg = float(data.get('weight_kg') or 500)
        moisture = data.get('moisture_level', 'Medium (55%)')
        
        prompt = (
            f"You are Jivahar Organic Fertilizer Specialist AI. A manufacturer is composting {weight_kg}kg of "
            f"'{waste_type}' with moisture level '{moisture}'. "
            f"Return a clean JSON object with keys: "
            f"'c_n_balance' (one sentence on what brown carbon materials like dry leaves or sawdust are needed to balance C:N ratio), "
            f"'inoculant' (recommended microbial culture like Trichoderma, Azotobacter, or EM solution), "
            f"'days_required' (integer between 21 and 35), "
            f"'expected_npk' (estimated NPK ratio string like '3.5 - 2.0 - 2.2'), "
            f"'recipe_summary' (two sentences describing the ideal composting procedure and aeration schedule)."
        )
        
        raw_res = call_ollama_llm(prompt, format_json=True, timeout=7, max_tokens=90)
        rec = None
        if raw_res:
            try:
                import json
                rec = json.loads(raw_res)
            except Exception:
                pass
                
        if not rec:
            # Fallback formulation
            rec = {
                "c_n_balance": f"Add ~{round(weight_kg * 0.4)}kg of dry carbon materials (sawdust, crushed dry leaves, or shredded bagasse) to achieve an optimal C:N ratio of 30:1.",
                "inoculant": "Trichoderma Viride & Effective Microorganisms (EM-1) Solution",
                "days_required": 28,
                "expected_npk": "3.5 - 2.2 - 2.5 (Enriched Bio-Compost)",
                "recipe_summary": "Pre-shred food waste, mix with carbon bulking agent, and maintain pile moisture at 55%. Turn windrow every 4 days to ensure aerobic conditions and sustain thermophilic temperatures above 55°C."
            }
            
        return jsonify({
            "success": True,
            "waste_type": waste_type,
            "weight_kg": weight_kg,
            "recommendation": rec,
            "model_used": OLLAMA_MODEL
        }), 200
    except Exception as e:
        print("Compost recommendation error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


# ==============================================================================
# MULTI-ROLE FEEDBACK, RATING & BAYESIAN TRUST SCORING SYSTEM REST APIS
# ==============================================================================

@app.route('/api/transactions/<transaction_id>/feedback', methods=['POST'])
@app.route('/api/donations/<transaction_id>/feedback', methods=['POST'])
def submit_transaction_feedback(transaction_id):
    """
    Submits structured peer review for a completed transaction/donation.
    Roles: Reviewers (Recipients/NGOs, Couriers/Volunteers, Buyers).
    Updates parent record & triggers Bayesian Trust Engine recalculation.
    """
    try:
        from bson import ObjectId
        data = request.json or {}
        
        # 1. Resolve Transaction / Donation Document
        query_id = ObjectId(transaction_id) if (len(str(transaction_id)) == 24 and ObjectId.is_valid(str(transaction_id))) else str(transaction_id)
        
        transaction = donations_collection.find_one({"_id": query_id})
        is_donation = True
        if not transaction:
            # Fallback for manufacturer or marketplace orders
            transaction = db['manufacturer_orders'].find_one({"_id": query_id})
            is_donation = False
            
        if not transaction:
            return jsonify({
                "success": False,
                "message": f"Transaction record #{transaction_id} not found."
            }), 404
            
        # 2. Verify Terminal State: Must be Delivered or Completed
        status = str(transaction.get('status', '')).strip().title()
        assignment_status = str(transaction.get('assignment_status', '')).strip().title()
        is_completed = (status in ['Delivered', 'Completed']) or ('Delivered' in assignment_status)
        
        if not is_completed:
            return jsonify({
                "success": False,
                "message": f"Feedback can only be submitted once the transaction has reached terminal state (Delivered/Completed). Current status is '{status}'."
            }), 400
            
        # 3. Resolve Target User (Entity being evaluated)
        target_user_id = data.get('target_user_id') or transaction.get('donor_id') or transaction.get('user_id')
        if not target_user_id:
            # Fallback by email lookup
            donor_email = transaction.get('donor_email')
            if donor_email:
                u = users_collection.find_one({"email": donor_email})
                if u:
                    target_user_id = str(u['_id'])
                    
        if not target_user_id:
            return jsonify({
                "success": False,
                "message": "Target provider/donor for this transaction could not be resolved."
            }), 400
            
        target_user_id = str(target_user_id)
        
        # 4. Normalize Reviewer Role & Identity
        raw_role = (data.get('author_role') or 'recipient').strip().lower()
        if raw_role in ['ngo', 'charity', 'shelter']:
            author_role = 'recipient'
        elif raw_role in ['volunteer', 'courier', 'driver']:
            author_role = 'courier'
        else:
            author_role = raw_role
            
        author_id = data.get('author_id')
        if not author_id:
            if author_role == 'recipient':
                author_id = transaction.get('assigned_ngo', {}).get('id') or transaction.get('claimed_by_id')
            elif author_role == 'courier':
                author_id = transaction.get('volunteer_id')
        author_id = str(author_id) if author_id else None
        
        author_name = data.get('author_name')
        if not author_name:
            if author_role == 'recipient':
                author_name = transaction.get('assigned_ngo', {}).get('name') or "Verified Recipient"
            elif author_role == 'courier':
                author_name = transaction.get('volunteer') or "Verified Courier"
            else:
                author_name = "Community Partner"
                
        # 5. Prevent Duplicate Submissions for this role / author
        flag_key = f"has_feedback_from_{author_role}"
        if transaction.get(flag_key):
            return jsonify({
                "success": False,
                "message": f"Feedback has already been submitted by {author_role} for this transaction."
            }), 409
            
        dup_query = {
            "transaction_id": str(transaction_id),
            "author_role": author_role
        }
        if author_id:
            dup_query = {
                "transaction_id": str(transaction_id),
                "$or": [{"author_role": author_role}, {"author_id": author_id}]
            }
        if feedbacks_collection.find_one(dup_query):
            return jsonify({
                "success": False,
                "message": "Feedback from this author has already been recorded for this transaction."
            }), 409
            
        # 6. Parse and Validate Ratings
        try:
            rating = float(data.get('rating', 5))
            rating = max(1.0, min(5.0, rating))
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "message": "Invalid overall rating. Must be a numeric value between 1.0 and 5.0."
            }), 400
            
        def _parse_sub_rating(val, default):
            try:
                if val is not None:
                    return max(1.0, min(5.0, float(val)))
            except (ValueError, TypeError):
                pass
            return default

        quality_rating = _parse_sub_rating(data.get('quality_rating'), rating)
        packaging_rating = _parse_sub_rating(data.get('packaging_rating'), rating)
        punctuality_rating = _parse_sub_rating(data.get('punctuality_rating'), rating)
        feedback_text = (data.get('feedback_text') or '').strip()
        
        # 7. Insert Record into 'feedbacks' Collection with Karma Points Awarded
        now_iso = datetime.now(timezone.utc).isoformat()
        temp_feedback_data = {
            "author_role": author_role,
            "rating": rating,
            "quality_rating": quality_rating,
            "packaging_rating": packaging_rating,
            "punctuality_rating": punctuality_rating,
            "feedback_text": feedback_text
        }
        karma_awarded, karma_breakdown = GamificationEngine.calculate_feedback_karma(temp_feedback_data)

        feedback_record = {
            "transaction_id": str(transaction_id),
            "target_user_id": target_user_id,
            "author_id": author_id,
            "author_name": author_name,
            "author_role": author_role,
            "rating": rating,
            "quality_rating": quality_rating,
            "packaging_rating": packaging_rating,
            "punctuality_rating": punctuality_rating,
            "feedback_text": feedback_text,
            "karma_points_awarded": karma_awarded,
            "karma_breakdown": karma_breakdown,
            "created_at": now_iso
        }
        
        insert_res = feedbacks_collection.insert_one(feedback_record)
        feedback_id = str(insert_res.inserted_id)
        feedback_record['_id'] = feedback_id
        
        # 8. Append to Parent Transaction Document
        update_parent = {
            "$push": {"feedbacks": feedback_id},
            "$set": {
                flag_key: True,
                f"feedback_{author_role}_id": feedback_id,
                "last_feedback_at": now_iso
            }
        }
        if is_donation:
            donations_collection.update_one({"_id": query_id}, update_parent)
        else:
            db['manufacturer_orders'].update_one({"_id": query_id}, update_parent)
            
        # 9. Trigger Bayesian Trust Engine Recalculation
        trust_result = BayesianTrustEngine.calculate_trust_score(target_user_id, db)

        # 9.5. Trigger Gamification & Karma Points Engine Recalculation
        donor_gamification = GamificationEngine.calculate_donor_karma(target_user_id, db)
        try:
            target_user_oid = ObjectId(target_user_id) if (len(target_user_id) == 24 and ObjectId.is_valid(target_user_id)) else target_user_id
            users_collection.update_one(
                {"_id": target_user_oid},
                {"$set": {
                    "karma_points": donor_gamification["total_karma"],
                    "tier_badge": donor_gamification["tier_badge"],
                    "feedback_karma": donor_gamification["feedback_karma"],
                    "meals_donated": donor_gamification["meals_donated"],
                    "last_gamification_update": now_iso
                }}
            )
        except Exception as ge:
            print("[Gamification] User sync note:", ge)
        
        # Log to administrative audit trail
        try:
            admin_audit_logs.insert_one({
                "action": "feedback_submitted",
                "transaction_id": str(transaction_id),
                "feedback_id": feedback_id,
                "target_user_id": target_user_id,
                "author_role": author_role,
                "rating": rating,
                "karma_awarded": karma_awarded,
                "updated_trust_score": trust_result["trust_score"],
                "timestamp": now_iso
            })
        except Exception:
            pass
            
        # 10. Return 201 Created with Updated Metrics & Karma Breakdown
        return jsonify({
            "success": True,
            "message": f"Feedback submitted successfully! +{karma_awarded} Karma Points awarded to {author_role.title()}'s partner.",
            "feedback": feedback_record,
            "karma_points_awarded": karma_awarded,
            "karma_breakdown": karma_breakdown,
            "donor_gamification": donor_gamification,
            "trust_score": trust_result["trust_score"],
            "trust_tier": trust_result["tier_label"],
            "trust_badge": trust_result["tier"],
            "trust_metrics": trust_result["metrics"]
        }), 201
        
    except Exception as e:
        print("[Feedback API] Error submitting feedback:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/transactions/<transaction_id>/feedback', methods=['GET'])
@app.route('/api/donations/<transaction_id>/feedback', methods=['GET'])
def get_transaction_feedback_status(transaction_id):
    """
    Returns feedback submission status and submitted reviews for a specific transaction.
    """
    try:
        from bson import ObjectId
        query_id = ObjectId(transaction_id) if (len(str(transaction_id)) == 24 and ObjectId.is_valid(str(transaction_id))) else str(transaction_id)
        
        donation = donations_collection.find_one({"_id": query_id}) or db['manufacturer_orders'].find_one({"_id": query_id})
        
        feedbacks = list(feedbacks_collection.find({"transaction_id": str(transaction_id)}))
        for fb in feedbacks:
            fb['_id'] = str(fb['_id'])
            
        has_recipient = any(f.get('author_role') == 'recipient' for f in feedbacks) or bool(donation and donation.get('has_feedback_from_recipient'))
        has_courier = any(f.get('author_role') in ['courier', 'volunteer'] for f in feedbacks) or bool(donation and (donation.get('has_feedback_from_courier') or donation.get('has_feedback_from_volunteer')))
        is_completed = bool(donation and (str(donation.get('status', '')).strip().title() in ['Delivered', 'Completed'] or 'Delivered' in str(donation.get('assignment_status', '')).strip().title()))
        
        return jsonify({
            "success": True,
            "transaction_id": str(transaction_id),
            "feedbacks": feedbacks,
            "has_feedback_from_recipient": has_recipient,
            "has_feedback_from_courier": has_courier,
            "has_feedback_from_volunteer": has_courier,
            "is_completed": is_completed
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/users/<user_id>/feedbacks', methods=['GET'])
def get_user_feedbacks(user_id):
    """
    Returns paginated list of all peer reviews received by the user,
    aggregated star average, category breakdown, and current Bayesian Trust metrics.
    """
    try:
        from bson import ObjectId
        page = max(1, int(request.args.get('page', 1)))
        limit = max(1, min(100, int(request.args.get('limit', 10))))
        role_filter = request.args.get('role')
        
        user_queries = [str(user_id)]
        if len(str(user_id)) == 24 and ObjectId.is_valid(str(user_id)):
            user_queries.append(ObjectId(user_id))
            
        user_doc = users_collection.find_one({"_id": {"$in": user_queries}})
        user_name = user_doc.get('name', 'Community Provider') if user_doc else 'Community Provider'
        
        # Calculate fresh Bayesian Trust Score
        trust_result = BayesianTrustEngine.calculate_trust_score(str(user_id), db)
        
        # Query matching feedbacks
        fb_query = {"target_user_id": {"$in": user_queries}}
        if role_filter and role_filter != 'all':
            norm_role = role_filter.lower()
            if norm_role in ['ngo', 'recipient']:
                fb_query["author_role"] = "recipient"
            elif norm_role in ['volunteer', 'courier']:
                fb_query["author_role"] = "courier"
            else:
                fb_query["author_role"] = norm_role
                
        total_count = feedbacks_collection.count_documents(fb_query)
        cursor = feedbacks_collection.find(fb_query).sort("created_at", -1).skip((page - 1) * limit).limit(limit)
        
        feedbacks = []
        for item in cursor:
            item['_id'] = str(item['_id'])
            feedbacks.append(item)
            
        # Compute category averages and rating distribution across all feedbacks
        all_feedbacks = list(feedbacks_collection.find({"target_user_id": {"$in": user_queries}}))
        rating_dist = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
        ratings = []
        quality_ratings = []
        packaging_ratings = []
        punctuality_ratings = []
        
        for fb in all_feedbacks:
            r = fb.get('rating')
            if r is not None:
                r_val = float(r)
                ratings.append(r_val)
                star_bucket = max(1, min(5, int(round(r_val))))
                rating_dist[star_bucket] = rating_dist.get(star_bucket, 0) + 1
            if fb.get('quality_rating') is not None:
                quality_ratings.append(float(fb['quality_rating']))
            if fb.get('packaging_rating') is not None:
                packaging_ratings.append(float(fb['packaging_rating']))
            if fb.get('punctuality_rating') is not None:
                punctuality_ratings.append(float(fb['punctuality_rating']))
                
        def _avg(lst):
            return round(sum(lst) / len(lst), 2) if lst else 0.0
            
        aggregates = {
            "total_feedbacks": len(all_feedbacks),
            "average_rating": _avg(ratings),
            "quality_average": _avg(quality_ratings),
            "packaging_average": _avg(packaging_ratings),
            "punctuality_average": _avg(punctuality_ratings),
            "rating_distribution": rating_dist
        }
        
        return jsonify({
            "success": True,
            "user_id": str(user_id),
            "user_name": user_name,
            "feedbacks": feedbacks,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_count,
                "total_pages": math.ceil(total_count / limit) if total_count > 0 else 1
            },
            "aggregates": aggregates,
            "trust": {
                "score": trust_result["trust_score"],
                "tier_key": trust_result["tier_key"],
                "tier_label": trust_result["tier_label"],
                "tier_color": trust_result["tier_color"],
                "badge_class": trust_result["badge_class"],
                "tier": trust_result["tier"],
                "metrics": trust_result["metrics"]
            }
        }), 200
        
    except Exception as e:
        print("[User Feedbacks API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/users/<user_id>/trust-score', methods=['GET'])
def get_user_trust_score(user_id):
    """
    Returns real-time Bayesian Trust calculation details for any user.
    """
    try:
        res = BayesianTrustEngine.calculate_trust_score(str(user_id), db)
        return jsonify({
            "success": True,
            "user_id": str(user_id),
            "trust": res
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/admin/feedbacks', methods=['GET'])
def get_admin_feedbacks():
    """
    Admin governance endpoint to inspect, filter, search, and audit all platform feedbacks.
    """
    try:
        from bson import ObjectId
        search = (request.args.get('search') or '').strip()
        role_filter = (request.args.get('role') or '').strip().lower()
        rating_filter = request.args.get('rating')
        sort_by = request.args.get('sort_by', 'date')
        sort_order = -1 if request.args.get('sort_order', 'desc').lower() == 'desc' else 1
        page = max(1, int(request.args.get('page', 1)))
        limit = max(1, min(100, int(request.args.get('limit', 20))))
        
        query = {}
        if role_filter and role_filter != 'all':
            if role_filter in ['ngo', 'recipient']:
                query['author_role'] = 'recipient'
            elif role_filter in ['volunteer', 'courier']:
                query['author_role'] = 'courier'
            else:
                query['author_role'] = role_filter
            
        if rating_filter and rating_filter != 'all':
            try:
                r_val = float(rating_filter)
                query['rating'] = {"$gte": r_val, "$lt": r_val + 1}
            except ValueError:
                if rating_filter == 'low':
                    query['rating'] = {"$lt": 3.0}
                elif rating_filter == 'high':
                    query['rating'] = {"$gte": 4.0}
                    
        if search:
            regex_search = {"$regex": re.escape(search), "$options": "i"}
            query["$or"] = [
                {"feedback_text": regex_search},
                {"author_name": regex_search},
                {"author_role": regex_search},
                {"transaction_id": regex_search},
                {"target_user_id": regex_search}
            ]
            
        sort_field = "created_at" if sort_by == 'date' else "rating"
        total_count = feedbacks_collection.count_documents(query)
        cursor = feedbacks_collection.find(query).sort(sort_field, sort_order).skip((page - 1) * limit).limit(limit)
        
        feedbacks = []
        user_cache = {}
        for item in cursor:
            item['_id'] = str(item['_id'])
            t_id = item.get('target_user_id')
            if t_id:
                if t_id not in user_cache:
                    u_doc = users_collection.find_one({"_id": ObjectId(t_id) if len(t_id)==24 and ObjectId.is_valid(t_id) else t_id})
                    user_cache[t_id] = {
                        "name": u_doc.get('name', 'Unknown Provider') if u_doc else 'Unknown Provider',
                        "role": u_doc.get('role', 'donor') if u_doc else 'donor',
                        "trust_score": u_doc.get('trust_score', 83.3) if u_doc else 83.3,
                        "trust_tier_label": u_doc.get('trust_tier_label', 'Trusted Community Member') if u_doc else 'Trusted Community Member'
                    }
                item['target_user'] = user_cache[t_id]
            feedbacks.append(item)
            
        # Calculate platform summary stats
        total_platform_feedbacks = feedbacks_collection.count_documents({})
        all_ratings = [f.get('rating', 5.0) for f in feedbacks_collection.find({}, {"rating": 1})]
        avg_platform_rating = round(sum(all_ratings) / len(all_ratings), 2) if all_ratings else 5.0
        positive_count = sum(1 for r in all_ratings if r >= 4.0)
        positive_ratio = round((positive_count / len(all_ratings)) * 100, 1) if all_ratings else 100.0
        high_risk_users = users_collection.count_documents({"trust_score": {"$lt": 50.0}})
        
        return jsonify({
            "success": True,
            "feedbacks": feedbacks,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_count,
                "total_pages": math.ceil(total_count / limit) if total_count > 0 else 1
            },
            "summary": {
                "total_platform_feedbacks": total_platform_feedbacks,
                "avg_platform_rating": avg_platform_rating,
                "positive_ratio": positive_ratio,
                "high_risk_users_count": high_risk_users
            }
        }), 200
    except Exception as e:
        print("[Admin Feedbacks API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/admin/feedbacks/<feedback_id>/dispute', methods=['POST'])
def moderate_feedback(feedback_id):
    """
    Admin moderation endpoint to flag, dispute, or verify a review.
    Optionally adjusts penalty count on target user.
    """
    try:
        from bson import ObjectId
        data = request.json or {}
        action = data.get('action', 'flag')  # 'flag', 'dismiss', 'penalize'
        reason = data.get('reason', 'Administrative Audit')
        
        fb_id = ObjectId(feedback_id) if (len(str(feedback_id)) == 24 and ObjectId.is_valid(str(feedback_id))) else str(feedback_id)
        fb = feedbacks_collection.find_one({"_id": fb_id})
        if not fb:
            return jsonify({"success": False, "message": "Feedback not found."}), 404
            
        target_user_id = fb.get('target_user_id')
        now_iso = datetime.now(timezone.utc).isoformat()
        
        if action == 'penalize' and target_user_id:
            # Increment penalty count on user
            u_id = ObjectId(target_user_id) if len(target_user_id)==24 and ObjectId.is_valid(target_user_id) else target_user_id
            users_collection.update_one({"_id": u_id}, {"$inc": {"penalty_count": 1}})
            
        feedbacks_collection.update_one(
            {"_id": fb_id},
            {"$set": {
                "moderated": True,
                "moderation_action": action,
                "moderation_reason": reason,
                "moderated_at": now_iso
            }}
        )
        
        # Recalculate target trust score
        if target_user_id:
            BayesianTrustEngine.calculate_trust_score(target_user_id, db)
            
        return jsonify({
            "success": True,
            "message": f"Feedback successfully marked as '{action}'."
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==============================================================================
# GAMIFICATION & COMMUNITY HERO LEADERBOARDS REST APIS
# ==============================================================================
@app.route('/api/leaderboard', methods=['GET'])
def get_community_hero_leaderboard():
    """
    Public Community Hero Leaderboard ranking donors by Karma Points and Meals Rescued.
    Supports filtering by category (all, restaurant, college, individual, corporate)
    and timeframe (all_time, monthly).
    """
    try:
        category = (request.args.get('category') or 'all').strip().lower()
        timeframe = (request.args.get('timeframe') or 'all_time').strip().lower()
        try:
            limit = max(1, min(100, int(request.args.get('limit', 25))))
        except (ValueError, TypeError):
            limit = 25

        leaderboard = GamificationEngine.get_leaderboard(db, category=category, timeframe=timeframe, limit=limit)
        return jsonify({
            "success": True,
            "category": category,
            "timeframe": timeframe,
            "leaderboard": leaderboard,
            "total_participants": len(leaderboard)
        }), 200
    except Exception as e:
        print("[Leaderboard API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/donors/<donor_id>/gamification', methods=['GET'])
def get_donor_gamification_profile(donor_id):
    """
    Returns personalized gamification profile for a donor:
    Total Karma Points, meals donated, completed deliveries,
    Karma earned from NGO and Volunteer peer reviews,
    Tier badge, progress to next tier, and rank.
    """
    try:
        gamification = GamificationEngine.calculate_donor_karma(donor_id, db)
        
        # Calculate donor's current rank on the global leaderboard
        leaderboard = GamificationEngine.get_leaderboard(db, category="all", timeframe="all_time", limit=100)
        rank = None
        for entry in leaderboard:
            if str(entry.get("donor_id")) == str(donor_id):
                rank = entry.get("rank")
                break
        gamification["leaderboard_rank"] = rank or len(leaderboard) + 1

        return jsonify({
            "success": True,
            "donor_id": str(donor_id),
            "gamification": gamification
        }), 200
    except Exception as e:
        print("[Donor Gamification API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


# ===========================================================================
# JIVAHAR INTELLIGENCE - AI FOOD DEMAND & SUPPLY FORECASTING ROUTES
# ===========================================================================

@app.route('/api/intelligence/localities', methods=['GET'])
def get_intelligence_localities():
    """
    Returns the 12 Ballari locality profiles with coordinates,
    demographics, and base operational parameters.
    """
    try:
        localities = JivaharIntelligenceEngine.get_localities()
        return jsonify({
            "success": True,
            "total": len(localities),
            "localities": localities
        }), 200
    except Exception as e:
        print("[Intelligence API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/model-info', methods=['GET'])
def get_intelligence_model_info():
    """
    Returns metadata for Jivahar Intelligence models:
    algorithms, validation accuracy metrics (R2 > 0.99, MAE, WAPE),
    training period, and physical invariants enforced.
    """
    try:
        info = JivaharIntelligenceEngine.get_model_metadata()
        return jsonify({
            "success": True,
            "model_metadata": info
        }), 200
    except Exception as e:
        print("[Intelligence API] Error:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/demand', methods=['POST'])
def predict_food_demand():
    """
    Predicts expected food demand in kilograms and meal equivalents for a locality.
    """
    try:
        data = request.get_json(silent=True) or {}
        area_id = data.get('area_id')
        if not area_id:
            return jsonify({"success": False, "message": "Missing required field: area_id"}), 400

        date_str = data.get('date') or date.today().isoformat()
        overrides = data.get('overrides') or {}

        res = JivaharIntelligenceEngine.predict_demand(area_id, date_str, overrides)
        return jsonify({
            "success": True,
            "prediction": res
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        print("[Intelligence API] Error in predict_demand:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/supply', methods=['POST'])
def predict_food_supply():
    """
    Predicts expected food supply (both listed and collected kg) for a locality.
    Guarantees collected <= listed.
    """
    try:
        data = request.get_json(silent=True) or {}
        area_id = data.get('area_id')
        if not area_id:
            return jsonify({"success": False, "message": "Missing required field: area_id"}), 400

        date_str = data.get('date') or date.today().isoformat()
        overrides = data.get('overrides') or {}

        res = JivaharIntelligenceEngine.predict_supply(area_id, date_str, overrides)
        return jsonify({
            "success": True,
            "prediction": res
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        print("[Intelligence API] Error in predict_supply:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/forecast', methods=['POST'])
def forecast_food_balance():
    """
    Predicts demand and supply, computes surplus/deficit, and generates
    operational distribution recommendations.
    """
    try:
        data = request.get_json(silent=True) or {}
        area_id = data.get('area_id')
        if not area_id:
            return jsonify({"success": False, "message": "Missing required field: area_id"}), 400

        date_str = data.get('date') or date.today().isoformat()
        overrides = data.get('overrides') or {}

        res = JivaharIntelligenceEngine.forecast_locality(area_id, date_str, overrides)
        return jsonify({
            "success": True,
            "forecast": res
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        print("[Intelligence API] Error in forecast_food_balance:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/city-overview', methods=['GET'])
def get_intelligence_city_overview():
    """
    City-wide daily food balance dashboard across all 12 Ballari localities,
    including aggregated totals and AI-optimized surplus-to-deficit routing matrix.
    """
    try:
        date_str = request.args.get('date') or date.today().isoformat()
        overview = JivaharIntelligenceEngine.get_city_overview(date_str)
        return jsonify({
            "success": True,
            "city_overview": overview
        }), 200
    except Exception as e:
        print("[Intelligence API] Error in city-overview:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/simulate', methods=['POST'])
def simulate_intelligence_scenario():
    """
    Simulates What-If intervention scenarios (e.g., donor scale-up, festival surges).
    """
    try:
        data = request.get_json(silent=True) or {}
        area_id = data.get('area_id')
        if not area_id:
            return jsonify({"success": False, "message": "Missing required field: area_id"}), 400

        date_str = data.get('date') or date.today().isoformat()
        donor_scale = float(data.get('donor_scale', 1.0))
        ngo_scale = float(data.get('ngo_scale', 1.0))
        beneficiary_scale = float(data.get('beneficiary_scale', 1.0))
        is_festival = bool(data.get('is_festival', False))
        is_weekend = bool(data.get('is_weekend', False))

        sim = JivaharIntelligenceEngine.simulate_scenario(
            area_id=area_id,
            date_str=date_str,
            donor_scale=donor_scale,
            ngo_scale=ngo_scale,
            beneficiary_scale=beneficiary_scale,
            is_festival=is_festival,
            is_weekend=is_weekend
        )
        return jsonify({
            "success": True,
            "simulation": sim
        }), 200
    except ValueError as ve:
        return jsonify({"success": False, "message": str(ve)}), 400
    except Exception as e:
        print("[Intelligence API] Error in simulate_intelligence_scenario:", e)
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/intelligence/locality-alert', methods=['GET'])
def get_locality_alert():
    """
    Returns targeted intelligence alert for a given donor or NGO locality / GPS.
    Used on NGO and Donor dashboards to indicate local food demand pressure.
    """
    try:
        loc_query = request.args.get('locality')
        lat = request.args.get('lat', type=float)
        lon = request.args.get('lon', type=float)

        matched_loc = JivaharIntelligenceEngine.resolve_locality(query=loc_query, lat=lat, lon=lon)
        forecast = JivaharIntelligenceEngine.forecast_locality(matched_loc['area_id'])

        return jsonify({
            "success": True,
            "locality": matched_loc,
            "forecast": forecast
        }), 200
    except Exception as e:
        print("[Intelligence API] Error in locality-alert:", e)
        return jsonify({"success": False, "message": str(e)}), 500


# =====================================================================
# Q1 RESEARCH ROADMAP API SUITE (F0, F3, F5, F6, F7, F8, F9, F10, F11, F12, F15)
# =====================================================================

@app.route('/api/q1/health', methods=['GET'])
def q1_research_health():
    """Returns active operational status of all 11 Q1 research modules."""
    return jsonify({
        "success": True,
        "research_suite": "Jivahar Q1 Scientific & Algorithmic Innovation Suite",
        "active_modules": {
            "F0": {"name": "Ecosystem Simulator & Discrete-Event Testbed", "status": "ONLINE"},
            "F3": {"name": "Spoilage- & Acceptance-Aware Top-k Dispatch", "status": "ONLINE"},
            "F5": {"name": "Probabilistic Quantile Forecasting & Rolling-Origin CV", "status": "ONLINE"},
            "F6": {"name": "Robust Bayesian Trust Engine & Adversarial Simulator", "status": "ONLINE"},
            "F7": {"name": "ICMR-NIN 2017 Nutrition & Need-Aware Matching", "status": "ONLINE"},
            "F8": {"name": "4-Tier Food Recovery Hierarchy & Cost-Sensitive Triage", "status": "ONLINE"},
            "F9": {"name": "Compost Process Digital Twin & Indian FCO Compliance", "status": "ONLINE"},
            "F10": {"name": "IPCC LCA Carbon Accounting & Monte Carlo Engine", "status": "ONLINE"},
            "F11": {"name": "Grounded Auditable Assistant & FSSAI RAG", "status": "ONLINE"},
            "F12": {"name": "Differential Privacy & Cryptographic Audit Ledger", "status": "ONLINE"},
            "F15": {"name": "Anticipatory Surplus Prediction & Courier Pre-Positioning", "status": "ONLINE"}
        },
        "audit_ledger_blocks": len(q1_audit_ledger.chain),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200


# --- F0: Ecosystem Simulator ---
@app.route('/api/q1/f0/benchmark', methods=['POST'])
def run_f0_benchmark():
    """Runs Monte Carlo discrete-event benchmark comparing 5 dispatch policies."""
    try:
        data = request.get_json() or {}
        num_seeds = int(data.get('num_seeds', 5))
        donations_per_day = int(data.get('donations_per_day', 20))
        ambient_temp_c = float(data.get('ambient_temp_c', 32.0))

        benchmark_res = EcosystemSimulator.run_benchmark(
            num_seeds=min(20, max(2, num_seeds)),
            donations_per_day=min(50, max(5, donations_per_day)),
            ambient_temp_c=ambient_temp_c
        )
        return jsonify({"success": True, "benchmark": benchmark_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F3: Spoilage- & Acceptance-Aware Top-k Dispatch ---
@app.route('/api/q1/f3/dispatch-plan', methods=['POST'])
def plan_f3_dispatch():
    """Calculates top-k parallel dispatch with Arrhenius spoilage utility discount."""
    try:
        data = request.get_json() or {}
        donor_lat = float(data.get('donor_lat', 15.148))
        donor_lon = float(data.get('donor_lon', 76.920))
        donation_qty_kg = float(data.get('quantity_kg', 25.0))
        remaining_safe_hours = float(data.get('remaining_safe_hours', 2.5))
        is_veg = bool(data.get('is_veg', True))

        plan = SpoilageAwareDispatchEngine.plan_top_k_parallel_dispatch(
            donor_lat=donor_lat,
            donor_lon=donor_lon,
            donation_qty_kg=donation_qty_kg,
            remaining_safe_hours=remaining_safe_hours,
            is_veg=is_veg
        )
        return jsonify({"success": True, "dispatch_plan": plan}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f3/batch-pickups', methods=['POST'])
def consolidate_f3_batch_pickups():
    """Consolidates nearby pending donations into optimized batch pickups."""
    try:
        data = request.get_json() or {}
        donations = data.get('donations', [])
        max_dist_km = float(data.get('max_cluster_radius_km', 1.5))

        clusters = SpoilageAwareDispatchEngine.consolidate_batch_pickups(
            donations=donations,
            max_cluster_radius_km=max_dist_km
        )
        return jsonify({"success": True, "clusters": clusters}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F5: Probabilistic Quantile Forecasting ---
@app.route('/api/q1/f5/quantiles', methods=['GET'])
def get_f5_quantiles():
    """Returns calibrated p10, p50, p90 forecasts with SHAP-like attribution."""
    try:
        loc_id = request.args.get('locality_id', 'LOC_01_GANDHINAGAR')
        dow = int(request.args.get('day_of_week', 5))
        is_event = request.args.get('is_event', 'false').lower() == 'true'
        ambient_temp = float(request.args.get('ambient_temp_c', 32.0))
        event_name = request.args.get('event_name', 'NONE')

        forecast = ProbabilisticForecastingEngine.predict_quantiles(
            locality_id=loc_id,
            day_of_week=dow,
            is_event=is_event,
            ambient_temp_c=ambient_temp,
            event_name=event_name
        )
        return jsonify({"success": True, "quantile_forecast": forecast}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f5/rolling-cv', methods=['GET'])
def get_f5_rolling_cv():
    """Runs rolling-origin time-series cross-validation and pinball losses."""
    try:
        loc_id = request.args.get('locality_id', 'LOC_01_GANDHINAGAR')
        splits = int(request.args.get('n_splits', 4))
        cv_res = ProbabilisticForecastingEngine.evaluate_rolling_origin_cv(
            locality_id=loc_id,
            n_splits=splits
        )
        return jsonify({"success": True, "cross_validation": cv_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F6: Robust Bayesian Trust Engine ---
@app.route('/api/q1/f6/trust-score', methods=['POST'])
def calculate_f6_trust():
    """Computes robust Bayesian reputation with Beta(10,2) prior and time decay."""
    try:
        data = request.get_json() or {}
        ratings = data.get('ratings', [])
        trust_res = RobustTrustEngine.calculate_bayesian_trust(ratings)
        return jsonify({"success": True, "trust_assessment": trust_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f6/simulate-attack', methods=['POST'])
def simulate_f6_attack():
    """Simulates Sybil or ballot-stuffing attack and measures defense efficacy."""
    try:
        data = request.get_json() or {}
        attack_type = data.get('attack_type', 'sybil_inflation')
        n_attackers = int(data.get('n_attackers', 10))
        base_ratings = data.get('base_ratings', [])

        attack_res = RobustTrustEngine.simulate_adversarial_attack(
            base_ratings=base_ratings,
            attack_type=attack_type,
            n_attackers=n_attackers
        )
        return jsonify({"success": True, "simulation": attack_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F7: ICMR-NIN 2017 Nutrition & Need-Aware Matching ---
@app.route('/api/q1/f7/nutrition-analysis', methods=['POST'])
def analyze_f7_nutrition():
    """Calculates ICMR-NIN 2017 nutritional macronutrients and allergen flags."""
    try:
        data = request.get_json() or {}
        food_name = data.get('food_name', 'Vegetable Biryani / Pulao')
        quantity_kg = float(data.get('quantity_kg', 25.0))

        analysis = NutritionMatchingEngine.analyze_nutritional_content(
            food_name=food_name,
            quantity_kg=quantity_kg
        )
        return jsonify({"success": True, "nutrition_profile": analysis}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f7/match-beneficiaries', methods=['POST'])
def match_f7_beneficiaries():
    """Ranks recipient centers by nutritional affinity, dietary rules, and urgency."""
    try:
        data = request.get_json() or {}
        food_name = data.get('food_name', 'Vegetable Biryani / Pulao')
        quantity_kg = float(data.get('quantity_kg', 25.0))
        candidate_ngos = data.get('candidate_ngos')

        matches = NutritionMatchingEngine.match_donation_to_beneficiaries(
            food_name=food_name,
            quantity_kg=quantity_kg,
            candidate_ngos=candidate_ngos
        )
        return jsonify({"success": True, "ranked_recipients": matches}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F8: 4-Tier Food Recovery Hierarchy Triage ---
@app.route('/api/q1/f8/triage-consignment', methods=['POST'])
def triage_f8_consignment():
    """Classifies surplus food into UNEP/EPA 4-tier recovery hierarchy."""
    try:
        data = request.get_json() or {}
        food_name = data.get('food_name', 'Cooked Rice')
        qty = float(data.get('quantity_kg', 30.0))
        safe_hours = float(data.get('remaining_safe_hours', 2.5))
        smell_ok = bool(data.get('sensory_smell_fresh', True))
        visual_ok = bool(data.get('sensory_visual_fresh', True))
        is_spiced = bool(data.get('is_onion_garlic_heavy', False))
        oil_lvl = data.get('oil_grease_level', 'MODERATE')
        lat = float(data.get('donor_lat', 15.148))
        lon = float(data.get('donor_lon', 76.920))

        triage_res = RecoveryHierarchyTriageEngine.triage_consignment(
            food_name=food_name,
            quantity_kg=qty,
            remaining_safe_hours=safe_hours,
            sensory_smell_fresh=smell_ok,
            sensory_visual_fresh=visual_ok,
            is_onion_garlic_heavy=is_spiced,
            oil_grease_level=oil_lvl,
            donor_lat=lat,
            donor_lon=lon
        )
        return jsonify({"success": True, "triage": triage_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F9: Compost Digital Twin Simulation ---
@app.route('/api/q1/f9/simulate-compost', methods=['POST'])
def simulate_f9_compost():
    """Digital twin thermal trajectory simulation with Indian FCO compliance checking."""
    try:
        data = request.get_json() or {}
        feedstock_kg = float(data.get('feedstock_kg', 1000.0))
        initial_cn = float(data.get('initial_cn_ratio', 28.0))
        initial_m = float(data.get('initial_moisture_pct', 55.0))
        days = int(data.get('duration_days', 42))

        sim_res = CompostDigitalTwinEngine.simulate_windrow_batch(
            feedstock_kg=feedstock_kg,
            initial_cn_ratio=initial_cn,
            initial_moisture_pct=initial_m,
            duration_days=days
        )
        return jsonify({"success": True, "digital_twin": sim_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F10: LCA Environmental & IPCC Carbon Accounting ---
@app.route('/api/q1/f10/lca-carbon', methods=['POST'])
def calculate_f10_lca():
    """Calculates cradle-to-gate LCA avoided methane and net carbon abatement."""
    try:
        data = request.get_json() or {}
        kg = float(data.get('food_saved_kg', 50.0))
        dist = float(data.get('transport_distance_km', 6.5))
        veh = data.get('vehicle_type', 'PETROL_TWO_WHEELER')
        tier = data.get('destination_tier', 'TIER_1_HUMAN')
        horizon = data.get('gwp_horizon', '100yr')

        lca_res = LCAEnvironmentalEngine.calculate_deterministic_lca(
            food_saved_kg=kg,
            transport_distance_km=dist,
            vehicle_type=veh,
            destination_tier=tier,
            gwp_horizon=horizon
        )
        return jsonify({"success": True, "lca": lca_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f10/monte-carlo', methods=['POST'])
def run_f10_monte_carlo():
    """Executes 10,000-draw Monte Carlo uncertainty propagation with 95% CIs."""
    try:
        data = request.get_json() or {}
        kg = float(data.get('food_saved_kg', 100.0))
        dist = float(data.get('transport_distance_km', 6.5))
        draws = int(data.get('n_draws', 10000))

        mc_res = LCAEnvironmentalEngine.run_monte_carlo_uncertainty(
            food_saved_kg=kg,
            transport_distance_km=dist,
            n_draws=min(20000, max(1000, draws))
        )
        return jsonify({"success": True, "monte_carlo": mc_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F11: Grounded Auditable Assistant & FSSAI RAG ---
@app.route('/api/q1/f11/ask', methods=['POST'])
def ask_f11_assistant():
    """Grounded RAG query over FSSAI regulations with faithfulness verification."""
    try:
        data = request.get_json() or {}
        query = data.get('query', 'What are the food safety holding temperatures?')
        lang = data.get('lang', 'en')

        # Provide live db context if available
        db_context = {
            "total_food_saved_kg": float(donations_collection.count_documents({}) * 25.0) if hasattr(donations_collection, 'count_documents') else 1850.0
        }

        ans = GroundedRAGAssistant.answer_query(
            query=query,
            lang=lang,
            db_context=db_context
        )
        return jsonify({"success": True, "assistant_response": ans}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F12: Privacy & Cryptographic Audit Ledger ---
@app.route('/api/q1/f12/audit-event', methods=['POST'])
def record_f12_event():
    """Appends an immutable event block to the SHA-256 hash-chained ledger."""
    try:
        data = request.get_json() or {}
        event_type = data.get('event_type', 'RECORD_VERIFIED')
        actor_id = data.get('actor_id', 'USER_ANON')
        payload = data.get('payload', {})

        block = q1_audit_ledger.record_audit_event(
            event_type=event_type,
            actor_id=actor_id,
            payload=payload
        )
        return jsonify({"success": True, "block": block}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f12/verify-chain', methods=['GET'])
def verify_f12_chain():
    """Cryptographically verifies every block in the audit ledger from genesis to head."""
    try:
        integrity = q1_audit_ledger.verify_chain_integrity()
        return jsonify({"success": True, "integrity_verification": integrity}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f12/privatize-metric', methods=['POST'])
def privatize_f12_metric():
    """Applies Laplace differential privacy mechanism to sensitive metric."""
    try:
        data = request.get_json() or {}
        true_val = float(data.get('true_value', 120.0))
        sensitivity = float(data.get('sensitivity', 25.0))
        epsilon = float(data.get('epsilon', 1.0))

        dp_res = PrivacyAndAuditEngine.apply_laplace_dp_to_metric(
            true_value=true_val,
            sensitivity=sensitivity,
            epsilon=epsilon
        )
        return jsonify({"success": True, "differential_privacy": dp_res}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- F15: Anticipatory Surplus Prediction & Pre-Positioning ---
@app.route('/api/q1/f15/predict-venue', methods=['GET'])
def predict_f15_venue():
    """Predicts surplus event occurrence and expected kg for a venue."""
    try:
        venue_id = request.args.get('venue_id', 'VENUE_01_ROYAL_PALACE')
        target_date = request.args.get('target_date', '2026-11-15')
        guests = request.args.get('guests', type=int)

        pred = AnticipatorySurplusEngine.predict_venue_surplus(
            venue_id=venue_id,
            target_date=target_date,
            booked_guests=guests
        )
        return jsonify({"success": True, "venue_prediction": pred}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/q1/f15/pre-positioning', methods=['GET'])
def plan_f15_pre_positioning():
    """Computes proactive courier staging allocations and optimal rendezvous centroid."""
    try:
        target_date = request.args.get('target_date', '2026-11-15')
        couriers = int(request.args.get('couriers', 6))

        plan = AnticipatorySurplusEngine.plan_courier_pre_positioning(
            target_date=target_date,
            available_couriers=couriers
        )
        return jsonify({"success": True, "pre_positioning_plan": plan}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=False, port=5000, threaded=True)