# -*- coding: utf-8 -*-
"""
Jivahar Hybrid Vector RAG Engine
Provides vector retrieval over official food safety regulations (FSSAI),
NGO shelter protocols, industrial composting science, and courier transit SOPs.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

# Curated knowledge chunks with official citations
KNOWLEDGE_DOCUMENTS = [
    {
        "id": "fssai_temp_control",
        "title": "FSSAI Safe Temperature Zones & Edibility Windows",
        "category": "food_safety",
        "source": "FSSAI Food Safety and Standards (Recovery and Distribution of Surplus Food) Regulations, 2019",
        "content": (
            "Under FSSAI guidelines, hot cooked food must be maintained at or above 60°C (140°F) during holding and transit. "
            "Cold perishable food (dairy, cut fruits, meat) must be stored at or below 5°C (41°F). "
            "The 2-Hour / 4-Hour Rule: Cooked food in the temperature danger zone (5°C to 60°C) must be consumed within 4 hours of preparation. "
            "Food that has remained in the danger zone for more than 4 hours is considered microbiologically unsafe for human consumption "
            "and must be redirected to registered bio-fertilizer manufacturers for industrial composting."
        ),
        "keywords": ["temperature", "safe", "fssai", "degree", "holding", "degrees", "celsius", "danger zone", "edibility", "shelf life", "hours", "spoiled", "hot food", "cold food"]
    },
    {
        "id": "fssai_donor_protection",
        "title": "Good Samaritan Legal Protections for Food Donors",
        "category": "legal",
        "source": "FSSAI Surplus Food Regulations & Indian Good Samaritan Law",
        "content": (
            "Food Business Operators (FBOs), restaurants, mandis, and individual donors who donate surplus food in good faith "
            "are protected from legal liability under FSSAI regulations, provided the food was safe, edible, and packaged in hygienic food-grade "
            "containers at the time of donation handover. Donors are not liable for subsequent third-party transit delays or improper recipient storage."
        ),
        "keywords": ["legal", "liability", "protection", "law", "lawsuit", "good samaritan", "fbo", "fssai protection", "responsible", "rules for donor"]
    },
    {
        "id": "ngo_intake_hygiene",
        "title": "NGO Shelter Intake & Food Handling Standard Operating Procedures",
        "category": "ngo_sop",
        "source": "Jivahar Partner NGO Food Safety Code & Hygiene SOP v2.4",
        "content": (
            "Upon consignment arrival, shelter receiving teams must: 1. Inspect container seals and verify edibility status on the Jivahar intake tag. "
            "2. Measure core temperature (hot food >= 60°C, cold food <= 5°C). 3. Employ First-In, First-Out (FIFO) kitchen distribution. "
            "4. Stage separate distribution lines for vegetarian, dairy-free, and common allergen meals. "
            "5. If a cooked meal package arrives cold or shows foul aroma, immediately flag it as rejected on the dashboard and redirect to composting."
        ),
        "keywords": ["ngo sop", "intake", "shelter procedure", "fifo", "hygiene", "allergy", "inspection", "receiving food", "distribution rules", "how to store"]
    },
    {
        "id": "compost_cn_ratio",
        "title": "Industrial Composting C:N Ratio & Carbon Bulking Formulation",
        "category": "composting",
        "source": "Central Pollution Control Board (CPCB) Bio-Fertilizer Standards & Soil Association Guidelines",
        "content": (
            "Optimal aerobic decomposition requires a Carbon-to-Nitrogen (C:N) ratio of 25:1 to 30:1. "
            "Raw kitchen food waste and vegetable mandis surplus are high in Nitrogen (C:N ratio ~ 12:1 to 15:1). "
            "To balance the pile and prevent anaerobic ammonia odor, manufacturers must mix ~40% by weight of dry carbonaceous bulking agents "
            "(hardwood sawdust, crushed dry leaves, rice husk, or shredded sugarcane bagasse). "
            "Maintain pile moisture at 50%–60% and turn windrows every 3–4 days to ensure aerobic oxygen concentrations above 10%."
        ),
        "keywords": ["cn ratio", "c:n", "carbon", "nitrogen", "sawdust", "recipe", "formula", "odor", "smell", "moisture", "aerobic", "bulking", "compost recipe"]
    },
    {
        "id": "compost_heat_pathogens",
        "title": "Thermophilic Temperature Phase for Pathogen Eradication",
        "category": "composting",
        "source": "Fertilizer Control Order (FCO) India Standards for Organic Bio-Fertilizers",
        "content": (
            "To qualify as certified organic bio-fertilizer under the Fertilizer Control Order (FCO), conversion batches must maintain "
            "thermophilic core temperatures between 55°C and 65°C for a minimum of 15 consecutive days with at least 5 turnings. "
            "This thermal cycle eradicates all weed seeds, Salmonella, and E. coli pathogens while fostering beneficial thermophilic Actinobacteria "
            "and producing rich dark humus with N-P-K nutrient density exceeding 3.0 - 2.0 - 2.0."
        ),
        "keywords": ["pathogen", "bacteria", "temperature", "thermophilic", "fco", "weed seeds", "ecoli", "salmonella", "organic fertilizer", "compost quality", "npk"]
    },
    {
        "id": "volunteer_courier_rules",
        "title": "Courier Safe Transport, Speed Windows & Transit Protocols",
        "category": "courier_sop",
        "source": "Jivahar Volunteer Delivery Transit Charter & Safety Manual",
        "content": (
            "Volunteer couriers must transport hot cooked food consignments within a maximum 45-minute transit window. "
            "Food containers must be kept strictly upright inside insulated thermal bags or padded food-grade crates to prevent spillage and heat loss. "
            "Couriers are prohibited from opening individual sealed containers. Upon arrival at the recipient shelter, couriers must obtain physical "
            "or digital delivery confirmation before marking the task as 'Delivered' on the mobile dashboard."
        ),
        "keywords": ["transit time", "courier rules", "delivery time", "speed", "spill", "crate", "bag", "thermal bag", "delivery protocol", "courier sop", "rules for volunteer"]
    }
]

class HybridRAGEngine:
    def __init__(self):
        self.docs = KNOWLEDGE_DOCUMENTS
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        
        # Build document corpus for vector indexing
        corpus = [f"{d['title']} {d['content']} {' '.join(d['keywords'])}" for d in self.docs]
        self.doc_vectors = self.vectorizer.fit_transform(corpus)

    def search(self, query, threshold=0.15, top_k=1):
        if not query or len(query.strip()) < 3:
            return None

        clean_q = re.sub(r'[^\w\s]', ' ', query.lower())
        q_vec = self.vectorizer.transform([clean_q])
        similarities = cosine_similarity(q_vec, self.doc_vectors)[0]

        best_idx = similarities.argmax()
        best_score = similarities[best_idx]

        if best_score >= threshold:
            doc = self.docs[best_idx]
            return {
                "id": doc["id"],
                "title": doc["title"],
                "source": doc["source"],
                "content": doc["content"],
                "category": doc["category"],
                "confidence": round(float(best_score), 2)
            }
        return None

# Global Singleton Instance
rag_engine = HybridRAGEngine()

def query_knowledge_rag(user_query):
    return rag_engine.search(user_query)

