"""
Multi-Role Feedback, Rating & Dynamic Bayesian Trust Scoring Engine
===================================================================
Implements Bayesian inference (Beta conjugate prior) incorporating:
  - Prior successes (alpha_0 = 10) & prior trials (beta_0 = 12) => Neutral baseline ~83.3/100
  - Evidence weighting for successfully completed transactions (+1.0 weight)
  - Peer reviews multi-criteria ratings (+2.0 weight multiplier)
  - Cancellation & anomaly/dispute penalties (-3.0 penalty weight)
  - Account age factor: W_age = min(1.0, account_age_days / 30)
  - Strict bounding: [0.0, 100.0]
  - Tier classification & dynamic badge metadata
"""

import math
from datetime import datetime, timezone
from bson import ObjectId


class BayesianTrustEngine:
    ALPHA_0 = 10.0  # Prior successes
    BETA_0 = 12.0   # Prior trials (Neutral baseline: 10/12 = 83.33)
    WEIGHT_COMPLETED = 1.0
    WEIGHT_REVIEW = 2.0
    WEIGHT_PENALTY = 3.0
    WEIGHT_CANCELLED = 1.0
    MATURITY_DAYS = 30.0

    TIER_PLATINUM = {
        "key": "platinum",
        "label": "Platinum Verified Partner",
        "min_score": 90.0,
        "max_score": 100.0,
        "color": "#10b981",          # Emerald / Gold Green
        "bg_color": "#ecfdf5",
        "border_color": "#10b981",
        "badge_class": "badge-platinum-glow",
        "icon": "fa-solid fa-certificate",
        "description": "Exceptional reliability, flawless completions, and stellar partner reviews."
    }

    TIER_TRUSTED = {
        "key": "trusted",
        "label": "Trusted Community Member",
        "min_score": 75.0,
        "max_score": 89.9,
        "color": "#2563eb",          # Blue
        "bg_color": "#eff6ff",
        "border_color": "#3b82f6",
        "badge_class": "badge-trusted-blue",
        "icon": "fa-solid fa-shield-check",
        "description": "Consistently dependable community member with verified track record."
    }

    TIER_STANDARD = {
        "key": "standard",
        "label": "Standard Member",
        "min_score": 50.0,
        "max_score": 74.9,
        "color": "#64748b",          # Slate / Neutral
        "bg_color": "#f8fafc",
        "border_color": "#94a3b8",
        "badge_class": "badge-standard-slate",
        "icon": "fa-solid fa-user-check",
        "description": "Active participant building baseline reliability."
    }

    TIER_HIGH_RISK = {
        "key": "high_risk",
        "label": "Under Review / High Risk",
        "min_score": 0.0,
        "max_score": 49.9,
        "color": "#ef4444",          # Amber / Red
        "bg_color": "#fef2f2",
        "border_color": "#f87171",
        "badge_class": "badge-risk-warning",
        "icon": "fa-solid fa-triangle-exclamation",
        "description": "Flagged for frequent cancellations, disputes, or substandard ratings."
    }

    @classmethod
    def get_tier(cls, score: float) -> dict:
        """Resolve score to tier definition."""
        if score >= cls.TIER_PLATINUM["min_score"]:
            return cls.TIER_PLATINUM
        elif score >= cls.TIER_TRUSTED["min_score"]:
            return cls.TIER_TRUSTED
        elif score >= cls.TIER_STANDARD["min_score"]:
            return cls.TIER_STANDARD
        else:
            return cls.TIER_HIGH_RISK

    @classmethod
    def calculate_raw_score(cls,
                            completed_count: int,
                            cancelled_count: int,
                            penalties_count: int,
                            ratings_list: list,
                            account_age_days: float) -> dict:
        """
        Pure mathematical Bayesian Trust calculation.
        
        Formula:
          W_age = min(1.0, max(0.0, account_age_days / 30.0))
          rating_sum = sum(rating_i / 5.0) * WEIGHT_REVIEW
          numerator = alpha_0 + W_age * (completed * WEIGHT_COMPLETED + rating_sum)
          denominator = beta_0 + W_age * (completed * WEIGHT_COMPLETED + len(ratings) * WEIGHT_REVIEW)
                        + cancelled * WEIGHT_CANCELLED + penalties * WEIGHT_PENALTY
          Trust Score = (numerator / denominator) * 100 bounded in [0.0, 100.0]
        """
        completed = max(0, int(completed_count))
        cancelled = max(0, int(cancelled_count))
        penalties = max(0, int(penalties_count))
        age_days = max(0.0, float(account_age_days))

        # Account age weighting factor
        w_age = min(1.0, age_days / cls.MATURITY_DAYS)

        # Process peer ratings
        valid_ratings = [float(r) for r in ratings_list if r is not None and 1.0 <= float(r) <= 5.0]
        review_count = len(valid_ratings)

        if review_count > 0:
            # Normalized star rating sum in range [0.2, 1.0] per review
            normalized_ratings_sum = sum((r / 5.0) for r in valid_ratings)
            weighted_review_numerator = cls.WEIGHT_REVIEW * normalized_ratings_sum
            weighted_review_denominator = cls.WEIGHT_REVIEW * review_count
            avg_rating = round(sum(valid_ratings) / review_count, 2)
        else:
            weighted_review_numerator = 0.0
            weighted_review_denominator = 0.0
            avg_rating = 0.0

        # Positive evidence modulated by account age maturity
        positive_evidence_num = w_age * ((cls.WEIGHT_COMPLETED * completed) + weighted_review_numerator)
        positive_evidence_den = w_age * ((cls.WEIGHT_COMPLETED * completed) + weighted_review_denominator)

        # Risk & penalty evidence (strictly unmodulated to prevent fraud)
        penalty_den = (cls.WEIGHT_CANCELLED * cancelled) + (cls.WEIGHT_PENALTY * penalties)

        numerator = cls.ALPHA_0 + positive_evidence_num
        denominator = cls.BETA_0 + positive_evidence_den + penalty_den

        if denominator <= 0.0:
            raw_score = 0.0
        else:
            raw_score = (numerator / denominator) * 100.0

        # Strictly bound between 0.0 and 100.0
        trust_score = round(max(0.0, min(100.0, raw_score)), 1)
        tier = cls.get_tier(trust_score)

        return {
            "trust_score": trust_score,
            "tier_key": tier["key"],
            "tier_label": tier["label"],
            "tier_color": tier["color"],
            "badge_class": tier["badge_class"],
            "tier": tier,
            "metrics": {
                "alpha_0": cls.ALPHA_0,
                "beta_0": cls.BETA_0,
                "completed_count": completed,
                "cancelled_count": cancelled,
                "penalties_count": penalties,
                "reviews_count": review_count,
                "average_rating": avg_rating,
                "account_age_days": round(age_days, 1),
                "account_age_weight": round(w_age, 3),
                "numerator": round(numerator, 3),
                "denominator": round(denominator, 3)
            }
        }

    @classmethod
    def calculate_trust_score(cls, target_user_id, db) -> dict:
        """
        Database integrated trust score calculation for a target user.
        Gathers evidence from donations and feedbacks collections,
        computes the Bayesian Trust score, updates the user document,
        and returns the full metrics packet.
        """
        if not target_user_id or db is None:
            return cls.calculate_raw_score(0, 0, 0, [], 30.0)

        # Normalize target_user_id for MongoDB queries (both ObjectId and string representations)
        user_queries = [str(target_user_id)]
        try:
            if len(str(target_user_id)) == 24 and ObjectId.is_valid(str(target_user_id)):
                user_queries.append(ObjectId(target_user_id))
        except Exception:
            pass

        # 1. Fetch user record for account age
        users_col = db['users']
        user = users_col.find_one({"_id": {"$in": user_queries}})

        created_at = None
        penalties_count = 0
        if user:
            created_at = user.get('created_at')
            penalties_count = int(user.get('penalty_count', 0)) + int(user.get('disputes_count', 0))

        # Compute account age in days
        now_utc = datetime.now(timezone.utc)
        age_days = 30.0  # default mature baseline
        if created_at:
            if isinstance(created_at, str):
                try:
                    dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    age_days = max(0.0, (now_utc - dt).total_seconds() / 86400.0)
                except Exception:
                    age_days = 30.0
            elif isinstance(created_at, datetime):
                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)
                age_days = max(0.0, (now_utc - created_at).total_seconds() / 86400.0)

        # 2. Count completed & cancelled transactions
        donations_col = db['donations']
        donor_match = {"$in": user_queries}

        # Terminal completed state: Delivered or Completed
        completed_count = donations_col.count_documents({
            "donor_id": donor_match,
            "status": {"$in": ["Delivered", "Completed"]}
        })

        # Cancelled donations
        cancelled_count = donations_col.count_documents({
            "donor_id": donor_match,
            "status": {"$regex": "^cancelled", "$options": "i"}
        })

        # 3. Fetch all peer reviews for this target user
        feedbacks_col = db['feedbacks']
        feedbacks_cursor = feedbacks_col.find({
            "target_user_id": {"$in": user_queries}
        })
        feedbacks = list(feedbacks_cursor)

        ratings_list = []
        quality_ratings = []
        packaging_ratings = []
        punctuality_ratings = []

        for f in feedbacks:
            r = f.get('rating')
            if r is not None:
                try:
                    ratings_list.append(float(r))
                except (ValueError, TypeError):
                    pass

            qr = f.get('quality_rating')
            if qr is not None:
                try:
                    quality_ratings.append(float(qr))
                except (ValueError, TypeError):
                    pass

            pkr = f.get('packaging_rating')
            if pkr is not None:
                try:
                    packaging_ratings.append(float(pkr))
                except (ValueError, TypeError):
                    pass

            pnr = f.get('punctuality_rating')
            if pnr is not None:
                try:
                    punctuality_ratings.append(float(pnr))
                except (ValueError, TypeError):
                    pass

        # 4. Perform Bayesian Calculation
        result = cls.calculate_raw_score(
            completed_count=completed_count,
            cancelled_count=cancelled_count,
            penalties_count=penalties_count,
            ratings_list=ratings_list,
            account_age_days=age_days
        )

        # Append detailed rating averages
        def _avg(arr):
            return round(sum(arr) / len(arr), 2) if arr else 0.0

        result["metrics"]["quality_average"] = _avg(quality_ratings)
        result["metrics"]["packaging_average"] = _avg(packaging_ratings)
        result["metrics"]["punctuality_average"] = _avg(punctuality_ratings)
        result["metrics"]["feedback_count"] = len(feedbacks)

        # 5. Persist updated trust metrics to user document
        now_iso = now_utc.isoformat()
        update_doc = {
            "trust_score": result["trust_score"],
            "trust_tier": result["tier_key"],
            "trust_tier_label": result["tier_label"],
            "trust_badge": {
                "tier": result["tier_key"],
                "label": result["tier_label"],
                "color": result["tier_color"],
                "badge_class": result["badge_class"],
                "score": result["trust_score"]
            },
            "trust_metrics": result["metrics"],
            "trust_updated_at": now_iso
        }

        try:
            users_col.update_one(
                {"_id": {"$in": user_queries}},
                {"$set": update_doc}
            )
        except Exception as e:
            print(f"[BayesianTrustEngine] Warning updating user trust doc: {e}")

        return result

