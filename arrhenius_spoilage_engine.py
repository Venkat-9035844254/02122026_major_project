"""
Arrhenius Thermodynamic Microbial Growth & Dynamic Food Spoilage Engine
========================================================================
Scientific Formulation:
  Bacterial and pathogen proliferation in cooked food (Bacillus cereus, Salmonella,
  Staphylococcus aureus, E. coli) accelerates exponentially with ambient temperature
  governed by the Arrhenius kinetic rate law:

    k(T) = k_ref * exp( -E_a / R * ( 1/T_ambient - 1/T_ref ) )

  Where:
    - T_ref = 293.15 K (20°C standard reference room temperature)
    - E_a = 65,000 J/mol (typical microbial spoilage activation energy)
    - R = 8.314 J/(mol*K) (Universal gas constant)
    - Relative Humidity (RH) accelerates surface water activity (aw)
    - Storage condition (Refrigerated, Frozen, Hot Holding, Room Temp) alters thermal kinetics

Dynamic Safety Tiers:
  - 🟢 Fresh: Safe consumption window > 3.0 hours
  - 🟡 Consuming Soon: Safe consumption window between 1.5 and 3.0 hours
  - 🟠 Urgent Rescue: Safe consumption window < 1.5 hours (Triggers 3 km Flash Courier Broadcast)
  - 🔴 Perished: Safe consumption window <= 0 (Auto-locks consignment from human consumption
      and immediately auto-redirects consignment to nearest bio-fertilizer manufacturer)
"""

import math
import os
import json
import urllib.request
from datetime import datetime, timezone, timedelta

# Universal Physical Constants
R_GAS_CONSTANT = 8.314           # J / (mol * K)
EA_ACTIVATION_ENERGY = 65000.0   # J / mol
T_REF_KELVIN = 293.15            # 20°C in Kelvin

# Food Category Baseline Safe Hours at 20°C, 50% Relative Humidity, Room Temperature
FOOD_CATEGORY_BASELINES = {
    "rice": 5.0,
    "biryani": 5.0,
    "pulao": 5.0,
    "dosa": 5.0,
    "idli": 5.0,
    "vada": 5.0,
    "dal": 4.5,
    "sambar": 4.5,
    "curry": 4.2,
    "gravy": 4.0,
    "paneer": 3.5,
    "dairy": 3.2,
    "milk": 3.0,
    "sweet": 3.5,
    "meat": 3.0,
    "chicken": 3.0,
    "fish": 2.8,
    "seafood": 2.8,
    "chutney": 3.5,
    "dip": 3.5,
    "roti": 8.0,
    "chapati": 8.0,
    "bread": 9.0,
    "bakery": 10.0,
    "dry snacks": 12.0,
    "salad": 5.0,
    "fruits": 18.0,
    "vegetables": 16.0,
    "general": 4.5
}

# Storage Method Kinetic Multipliers (S_storage)
STORAGE_FACTORS = {
    "room temperature": 1.00,
    "refrigerated": 0.20,       # Slows microbial growth ~5x (temperature ~4°C)
    "refrigerated (cold)": 0.20,
    "cold": 0.20,
    "frozen": 0.05,             # Slows microbial growth ~20x (temperature <= -18°C)
    "hot holding": 0.35,        # Kept above safety limit >60°C; inhibits vegetative growth
    "warm": 0.50
}


class ArrheniusSpoilageEngine:
    """
    Computes thermodynamic microbial safe consumption windows and real-time spoilage states.
    """

    @staticmethod
    def get_food_baseline_hours(food_name=""):
        name_lower = (food_name or "").lower()
        for key, hours in FOOD_CATEGORY_BASELINES.items():
            if key in name_lower:
                return hours
        return FOOD_CATEGORY_BASELINES["general"]

    @staticmethod
    def get_storage_factor(storage_condition=""):
        s_lower = (storage_condition or "room temperature").lower()
        for key, factor in STORAGE_FACTORS.items():
            if key in s_lower:
                return factor
        return 1.00

    @staticmethod
    def fetch_ambient_weather(lat=None, lng=None):
        """
        Retrieves real-time ambient temperature and humidity for donor GPS coordinates.
        Supports:
          1. OpenWeatherMap API (if OPENWEATHER_API_KEY environment variable provided)
          2. Free Open-Meteo public API (no API key required)
          3. Diurnal Solar Thermodynamic Seasonal Model (instant resilient local fallback)
        """
        lat_f = float(lat) if lat is not None else 15.1511
        lng_f = float(lng) if lng is not None else 76.9062

        # 1. Check for OpenWeatherMap API Key
        owm_key = os.environ.get("OPENWEATHER_API_KEY")
        if owm_key:
            try:
                url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat_f}&lon={lng_f}&appid={owm_key}&units=metric"
                req = urllib.request.Request(url, headers={'User-Agent': 'Jivahar-FoodRescue/1.0'})
                with urllib.request.urlopen(req, timeout=2.5) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode('utf-8'))
                        temp = float(data.get('main', {}).get('temp', 30.0))
                        hum = float(data.get('main', {}).get('humidity', 60.0))
                        return {
                            "temperature_c": round(temp, 1),
                            "humidity_percent": round(hum, 1),
                            "source": "OpenWeatherMap API",
                            "is_live_api": True
                        }
            except Exception as e:
                pass

        # 2. Open-Meteo Free API (Zero API key required)
        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat_f}&longitude={lng_f}&current=temperature_2m,relative_humidity_2m"
            req = urllib.request.Request(url, headers={'User-Agent': 'Jivahar-FoodRescue/1.0'})
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode('utf-8'))
                    cur = data.get('current', {})
                    temp = float(cur.get('temperature_2m', 31.0))
                    hum = float(cur.get('relative_humidity_2m', 62.0))
                    return {
                        "temperature_c": round(temp, 1),
                        "humidity_percent": round(hum, 1),
                        "source": "Open-Meteo Weather API",
                        "is_live_api": True
                    }
        except Exception as e:
            pass

        # 3. Autonomous Diurnal Solar Thermodynamic Seasonal Model (Instant Offline Fallback)
        # Calculates realistic ambient temperature and humidity based on hour of day in Indian subcontinent (IST: UTC+5:30)
        utc_now = datetime.now(timezone.utc)
        ist_now = utc_now + timedelta(hours=5, minutes=30)
        hour = ist_now.hour + (ist_now.minute / 60.0)

        # Diurnal temperature cycle: Minimum at 05:30 AM (~24°C), peak at 14:30 PM (~35.5°C)
        # Solar radiation model using cosine wave:
        cycle_rad = ((hour - 14.5) / 24.0) * 2.0 * math.pi
        t_base = 29.5
        t_amplitude = 6.0
        ambient_temp = t_base + (t_amplitude * math.cos(cycle_rad))

        # Humidity is inversely proportional to temperature (50% at midday peak, 78% at dawn)
        hum_base = 64.0
        hum_amplitude = 14.0
        ambient_hum = hum_base - (hum_amplitude * math.cos(cycle_rad))

        return {
            "temperature_c": round(ambient_temp, 1),
            "humidity_percent": round(max(30.0, min(95.0, ambient_hum)), 1),
            "source": "Diurnal Thermodynamic Seasonal Weather Engine",
            "is_live_api": False
        }

    @classmethod
    def calculate_spoilage_kinetics(cls, food_name, prep_time_input, storage_condition="Room Temperature", lat=None, lng=None, current_time=None):
        """
        Executes the Arrhenius Thermodynamic Microbial Growth Model.
        Returns: Comprehensive dictionary with remaining hours, safety tier, safe_until timestamp, and emergency triggers.
        """
        now = current_time or datetime.now(timezone.utc)
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)

        # 1. Parse Preparation Time
        prep_time = None
        if isinstance(prep_time_input, datetime):
            prep_time = prep_time_input
        elif isinstance(prep_time_input, str) and prep_time_input.strip():
            str_val = prep_time_input.strip()
            # Fast modern ISO 8601 parsing
            try:
                prep_time = datetime.fromisoformat(str_val.replace('Z', '+00:00') if 'Z' in str_val else str_val)
            except Exception:
                for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
                    try:
                        prep_time = datetime.strptime(str_val.replace('Z', '+00:00') if 'Z' in str_val else str_val, fmt)
                        break
                    except Exception:
                        continue

        if not prep_time:
            prep_time = now

        if prep_time.tzinfo is None:
            prep_time = prep_time.replace(tzinfo=timezone.utc)

        # 2. Fetch Ambient Weather
        weather = cls.fetch_ambient_weather(lat, lng)
        temp_c = weather["temperature_c"]
        hum_pct = weather["humidity_percent"]

        # 3. Arrhenius Rate Multiplier (M_arrhenius)
        temp_k = temp_c + 273.15
        exponent = (EA_ACTIVATION_ENERGY / R_GAS_CONSTANT) * ((1.0 / T_REF_KELVIN) - (1.0 / temp_k))
        # Prevent math overflow
        exponent = max(-5.0, min(5.0, exponent))
        m_arrhenius = math.exp(exponent)

        # 4. Humidity Multiplier (M_humidity)
        # Water activity increases bacterial colony growth when RH > 50%
        if hum_pct > 50.0:
            m_humidity = 1.0 + 0.5 * ((hum_pct - 50.0) / 50.0)
        else:
            m_humidity = 1.0

        # 5. Food Baseline & Storage Multiplier
        h_base = cls.get_food_baseline_hours(food_name)
        s_storage = cls.get_storage_factor(storage_condition)

        # 6. Total Safe Shelf Life (Hours)
        # T_safe = H_base / ( M_arrhenius * M_humidity * S_storage )
        total_denominator = m_arrhenius * m_humidity * s_storage
        if total_denominator <= 0.001:
            total_denominator = 0.001

        computed_safe_hours = h_base / total_denominator
        # Clamp within practical bounds (min 1.2 hrs in extreme desert heat, max 72 hrs frozen)
        safe_hours = round(max(1.2, min(72.0, computed_safe_hours)), 2)

        # 7. Elapsed and Remaining Time
        elapsed_seconds = max(0.0, (now - prep_time).total_seconds())
        elapsed_hours = round(elapsed_seconds / 3600.0, 2)

        safe_seconds_total = safe_hours * 3600.0
        safe_until_dt = prep_time + timedelta(seconds=safe_seconds_total)

        remaining_seconds = (safe_until_dt - now).total_seconds()
        remaining_hours = round(max(0.0, remaining_seconds / 3600.0), 2)

        # 8. Dynamic Tiers
        is_perished = remaining_seconds <= 0.0
        is_urgent_flash = (remaining_seconds > 0.0) and (remaining_hours <= 1.5)

        if is_perished:
            tier = "perished"
            badge_color = "#dc2626"    # Red
            status_text = "Perished"
            action_code = "AUTO_REDIRECT_BIO_FERTILIZER"
            message = "Safe consumption window exceeded. Auto-locked from human consumption and directed to nearest bio-fertilizer plant."
        elif is_urgent_flash:
            tier = "urgent_rescue"
            badge_color = "#f97316"    # Amber / Orange Pulsing
            status_text = "Urgent Rescue"
            action_code = "FLASH_BROADCAST_3KM"
            message = "Safe window below 90 minutes. Emergency Flash Broadcast activated for couriers within 3 km radius."
        elif remaining_hours <= 3.0:
            tier = "consuming_soon"
            badge_color = "#eab308"    # Yellow
            status_text = "Consuming Soon"
            action_code = "PRIORITY_DISPATCH"
            message = "Safe consumption window active. Prioritized for immediate collection."
        else:
            tier = "fresh"
            badge_color = "#16a34a"    # Green
            status_text = "Fresh"
            action_code = "STANDARD_CASSETTE"
            message = "Optimal freshness. Minimal pathogen proliferation risk under current storage."

        # Format remaining time cleanly (e.g. "2h 45m" or "32m" or "Expired")
        if is_perished:
            formatted_remaining = "Expired"
        else:
            rem_m = int(round(remaining_seconds / 60.0))
            hrs = rem_m // 60
            mins = rem_m % 60
            if hrs > 0:
                formatted_remaining = f"{hrs}h {mins}m"
            else:
                formatted_remaining = f"{mins}m"

        return {
            "success": True,
            "food_name": food_name or "Cooked Food",
            "storage_condition": storage_condition or "Room Temperature",
            "ambient_temp_c": temp_c,
            "humidity_percent": hum_pct,
            "weather_source": weather["source"],
            "arrhenius_multiplier": round(m_arrhenius, 3),
            "humidity_multiplier": round(m_humidity, 3),
            "storage_multiplier": round(s_storage, 3),
            "baseline_safe_hours": h_base,
            "total_safe_hours": safe_hours,
            "elapsed_hours": elapsed_hours,
            "remaining_hours": remaining_hours,
            "remaining_seconds": max(0, int(remaining_seconds)),
            "formatted_remaining": formatted_remaining,
            "safe_until": safe_until_dt.isoformat(),
            "tier": tier,
            "status": status_text,
            "badge_color": badge_color,
            "action_code": action_code,
            "message": message,
            "is_perished": is_perished,
            "is_urgent_flash": is_urgent_flash,
            "flash_broadcast_radius_km": 3.0 if is_urgent_flash else 0.0,
            "evaluated_at": now.isoformat()
        }

    @classmethod
    def evaluate_donation_shelf_life(cls, donation, current_time=None):
        """
        Evaluates a complete donation document containing multiple food items.
        Returns the most critical (shortest remaining time) shelf-life status as overall donation spoilage state.
        """
        items = donation.get('items', [])
        p_loc = donation.get('pickup_location') or donation.get('pickup_details') or {}
        lat = p_loc.get('latitude') or p_loc.get('lat')
        lng = p_loc.get('longitude') or p_loc.get('lng')

        if not items:
            prep_str = donation.get('created_at')
            if isinstance(prep_str, datetime):
                prep_str = prep_str.isoformat()
            return cls.calculate_spoilage_kinetics(
                food_name="Cooked Food Consignment",
                prep_time_input=prep_str,
                storage_condition="Room Temperature",
                lat=lat,
                lng=lng,
                current_time=current_time
            )

        evaluated_items = []
        most_critical = None

        for item in items:
            name = item.get('name', 'Cooked Food')
            prep = item.get('prep_time') or item.get('cooked_time') or donation.get('created_at')
            if isinstance(prep, datetime):
                prep = prep.isoformat()
            storage = item.get('storage_condition') or item.get('storage') or 'Room Temperature'

            spoilage = cls.calculate_spoilage_kinetics(
                food_name=name,
                prep_time_input=prep,
                storage_condition=storage,
                lat=lat,
                lng=lng,
                current_time=current_time
            )
            item['arrhenius_spoilage'] = spoilage
            evaluated_items.append(spoilage)

            if most_critical is None or spoilage['remaining_seconds'] < most_critical['remaining_seconds']:
                most_critical = spoilage

        return most_critical or cls.calculate_spoilage_kinetics("Cooked Food", donation.get('created_at'), lat=lat, lng=lng, current_time=current_time)
