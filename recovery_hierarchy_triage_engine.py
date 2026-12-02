"""
F8: Food Recovery Hierarchy Triage Engine
=========================================
Implements the UNEP / EPA / FSSAI 4-tier food recovery hierarchy with a cost-sensitive
decision matrix that heavily penalizes false-edible human dispatch while minimizing
unnecessary diversion to landfill.

Hierarchy Tiers:
  Tier 1: Human Consumption (Primary NGO & Shelter Food Rescue)
  Tier 2: Animal Feed / Gaushala (Vegetable trims, grains, safe non-spiced food to Gaushalas)
  Tier 3: Industrial Biogas / Anaerobic Digestion (Cooked meals, oily/spiced gravies to biomethanation)
  Tier 4: Aerobic Composting / Bio-Fertilizer (Solid organic residues, citrus/vegetables to compost piles)

Cost-Sensitive Matrix:
  - False-Human (perished food sent to humans): Cost = 100.0 (High safety risk)
  - False-Compost (edible fresh food dumped to compost): Cost = 20.0 (Preventable hunger waste)
  - True recovery matches optimize social and ecological utility.
"""

from typing import Dict, List, Any, Optional

class RecoveryHierarchyTriageEngine:

    # Destination Registry in Ballari Region
    BALLARI_DESTINATION_FACILITIES = {
        "TIER_1_HUMAN": [
            {"id": "FAC_HUMAN_01", "name": "Ballari Central Community Food Bank", "lat": 15.148, "lon": 76.920, "type": "HUMAN_RELIEF"},
            {"id": "FAC_HUMAN_02", "name": "Cantonment Night Shelter Kitchen", "lat": 15.158, "lon": 76.912, "type": "HUMAN_RELIEF"}
        ],
        "TIER_2_ANIMAL_FEED": [
            {"id": "FAC_ANIMAL_01", "name": "Sri Krishna Gaushala (Cowl Bazaar)", "lat": 15.132, "lon": 76.924, "type": "GAUSHALA_FEED"},
            {"id": "FAC_ANIMAL_02", "name": "Ballari Cattle Rescue & Dairy Cooperative", "lat": 15.165, "lon": 76.905, "type": "GAUSHALA_FEED"}
        ],
        "TIER_3_BIOGAS": [
            {"id": "FAC_BIOGAS_01", "name": "APMC Market Yard Biomethanation Facility", "lat": 15.172, "lon": 76.878, "type": "ANAEROBIC_DIGESTION"},
            {"id": "FAC_BIOGAS_02", "name": "Ballari City Municipal Corporation Bio-Gas Plant", "lat": 15.138, "lon": 76.945, "type": "ANAEROBIC_DIGESTION"}
        ],
        "TIER_4_COMPOST": [
            {"id": "FAC_COMPOST_01", "name": "Jivahar Green Compost & Soil Enhancement Yard", "lat": 15.180, "lon": 76.865, "type": "AEROBIC_COMPOST"},
            {"id": "FAC_COMPOST_02", "name": "Ballari Agro Bio-Fertilizer Manufacturing Hub", "lat": 15.120, "lon": 76.955, "type": "AEROBIC_COMPOST"}
        ]
    }

    # Asymmetric Misclassification Cost Matrix
    # Rows: True State, Columns: Assigned Tier
    # [Tier 1, Tier 2, Tier 3, Tier 4]
    COST_MATRIX = {
        "EDIBLE_HUMAN":       {"TIER_1_HUMAN": 0.0,   "TIER_2_ANIMAL_FEED": 12.0, "TIER_3_BIOGAS": 18.0, "TIER_4_COMPOST": 20.0},
        "SAFE_ANIMAL_ONLY":   {"TIER_1_HUMAN": 80.0,  "TIER_2_ANIMAL_FEED": 0.0,  "TIER_3_BIOGAS": 6.0,  "TIER_4_COMPOST": 10.0},
        "SPOILED_HIGH_ORGANIC":{"TIER_1_HUMAN": 100.0, "TIER_2_ANIMAL_FEED": 70.0, "TIER_3_BIOGAS": 0.0,  "TIER_4_COMPOST": 4.0},
        "ORGANIC_RESIDUE":    {"TIER_1_HUMAN": 100.0, "TIER_2_ANIMAL_FEED": 50.0, "TIER_3_BIOGAS": 8.0,  "TIER_4_COMPOST": 0.0}
    }

    @classmethod
    def triage_consignment(
        cls,
        food_name: str,
        quantity_kg: float,
        remaining_safe_hours: float,
        sensory_smell_fresh: bool = True,
        sensory_visual_fresh: bool = True,
        is_onion_garlic_heavy: bool = False,
        oil_grease_level: str = "MODERATE",  # "LOW", "MODERATE", "HIGH"
        donor_lat: float = 15.148,
        donor_lon: float = 76.920
    ) -> Dict[str, Any]:
        """
        Classifies donation into the optimal recovery hierarchy tier using safety constraints
        and cost-sensitive expected utility.
        """
        # Safety Gate 1: Perished or failed sensory checks CANNOT be Tier 1
        is_spoil_detected = (remaining_safe_hours <= 0.0) or (not sensory_smell_fresh) or (not sensory_visual_fresh) or ("spoil" in food_name.lower())
        can_be_human = (not is_spoil_detected) and (remaining_safe_hours >= 1.0)
        can_be_animal = (sensory_smell_fresh and sensory_visual_fresh and ("spoil" not in food_name.lower()))

        # Candidate assessment:
        if can_be_human:
            assigned_tier = "TIER_1_HUMAN"
            rationale = "Safe microbiological window and sound sensory indicators confirm suitability for immediate human feeding."
            routing_priority = "URGENT_HUMAN_DISPATCH" if remaining_safe_hours < 2.0 else "STANDARD_HUMAN_DISPATCH"

        elif can_be_animal and not is_onion_garlic_heavy and oil_grease_level in ("LOW", "MODERATE"):
            # Grains, bread, peelings, low spice -> Animal feed / Gaushala
            assigned_tier = "TIER_2_ANIMAL_FEED"
            rationale = "Past safe human temperature window or borderline freshness, but pure, non-pungent grains/greens suitable for dairy cattle & Gaushala feed."
            routing_priority = "GAUSHALA_TRANSFER"

        elif oil_grease_level == "HIGH" or is_onion_garlic_heavy or "biryani" in food_name.lower() or "curry" in food_name.lower() or "gravy" in food_name.lower():
            # Cooked oily, spiced food -> Anaerobic digestion / Biogas yields maximum methane energy
            assigned_tier = "TIER_3_BIOGAS"
            rationale = "High lipid, spice, moisture, or microbial load. Highly favorable feedstock for anaerobic digestion and biomethanation energy."
            routing_priority = "BIOMETHANATION_ROUTING"

        else:
            # High solid residue, leaves, peels, coarse fibers -> Composting
            assigned_tier = "TIER_4_COMPOST"
            rationale = "Solid organic matter optimal for aerobic windrow composting and microbial bio-fertilizer synthesis."
            routing_priority = "COMPOST_PLANT_TRANSFER"

        # Determine nearest facility for assigned tier
        facilities = cls.BALLARI_DESTINATION_FACILITIES[assigned_tier]
        def dist(f):
            return ((f["lat"] - donor_lat)**2 + (f["lon"] - donor_lon)**2)**0.5
        nearest_fac = min(facilities, key=dist)

        # Expected risk / misclassification cost estimation
        risk_costs = cls.COST_MATRIX.get(
            "EDIBLE_HUMAN" if assigned_tier == "TIER_1_HUMAN" else "SPOILED_HIGH_ORGANIC",
            {}
        )

        return {
            "food_name": food_name,
            "quantity_kg": round(quantity_kg, 2),
            "remaining_safe_hours": round(remaining_safe_hours, 2),
            "assigned_tier": assigned_tier,
            "routing_priority": routing_priority,
            "triage_rationale": rationale,
            "assigned_facility": nearest_fac,
            "safety_gate_passed": can_be_human,
            "hierarchy_level": {
                "TIER_1_HUMAN": 1,
                "TIER_2_ANIMAL_FEED": 2,
                "TIER_3_BIOGAS": 3,
                "TIER_4_COMPOST": 4
            }[assigned_tier],
            "cost_sensitive_profile": {
                "risk_penalty_score": risk_costs.get(assigned_tier, 0.0),
                "human_consumption_locked": not can_be_human
            }
        }
