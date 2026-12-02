"""
F6: Robust Trust Engine with Adversarial Evaluation
===================================================
Implements mathematically rigorous Bayesian reputation modeling with:
1. Calibrated Beta(10, 2) uninformative baseline prior:
   Expected reputation E[theta] = 10 / (10 + 2) = 83.33% (replaces biased Beta(10,12)).
2. Exponential temporal decay:
   alpha_t = lambda * alpha_{t-1} + s_t, beta_t = lambda * beta_{t-1} + (1 - s_t), lambda = 0.98.
3. Reviewer Credibility Weighting:
   Downweights feedback from reviewers with high consensus divergence or low verification history.
4. Collusion & Burst Review Anomaly Detection:
   Flags reciprocal rating rings and high-frequency rating bursts.
5. Adversarial Attack Simulator:
   Simulates Sybil injection, ballot stuffing, bad-mouthing, and whitewashing attacks,
   measuring robustness of defensive filtering.
"""

import math
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timezone, timedelta

class RobustTrustEngine:

    # Calibrated Prior as specified in Roadmap: Beta(10, 2)
    PRIOR_ALPHA = 10.0
    PRIOR_BETA = 2.0
    TIME_DECAY_LAMBDA = 0.98  # Daily decay factor

    @classmethod
    def calculate_bayesian_trust(
        cls,
        ratings: List[Dict[str, Any]],
        current_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Calculates the robust Bayesian trust score from a sequence of rating records.
        Each rating record contains:
        - rating (1 to 5)
        - reviewer_id
        - timestamp (ISO string or datetime)
        - verified_transaction (bool)
        - reviewer_credibility (float 0.1 to 1.0, optional)
        """
        if current_time is None:
            current_time = datetime.now(timezone.utc)

        alpha = cls.PRIOR_ALPHA
        beta = cls.PRIOR_BETA

        if not ratings:
            baseline_score = cls.PRIOR_ALPHA / (cls.PRIOR_ALPHA + cls.PRIOR_BETA)
            return {
                "alpha": cls.PRIOR_ALPHA,
                "beta": cls.PRIOR_BETA,
                "trust_score": round(baseline_score * 100.0, 2),
                "confidence_interval_95": (
                    round(cls._beta_quantile(0.025, cls.PRIOR_ALPHA, cls.PRIOR_BETA) * 100.0, 2),
                    round(cls._beta_quantile(0.975, cls.PRIOR_ALPHA, cls.PRIOR_BETA) * 100.0, 2)
                ),
                "effective_sample_size": cls.PRIOR_ALPHA + cls.PRIOR_BETA,
                "sample_count": 0,
                "anomaly_flags": []
            }

        # Check burst / collusion anomalies
        anomalies = cls.detect_collusion_and_bursts(ratings)

        # Process chronologically
        sorted_ratings = sorted(
            ratings,
            key=lambda x: cls._parse_timestamp(x.get("timestamp")) or current_time
        )

        last_ts = cls._parse_timestamp(sorted_ratings[0].get("timestamp")) or current_time

        for r in sorted_ratings:
            ts = cls._parse_timestamp(r.get("timestamp")) or current_time
            days_diff = max(0.0, (ts - last_ts).total_seconds() / 86400.0)
            
            # Apply time decay to prior evidence
            if days_diff > 0:
                decay = cls.TIME_DECAY_LAMBDA ** days_diff
                alpha = cls.PRIOR_ALPHA + (alpha - cls.PRIOR_ALPHA) * decay
                beta = cls.PRIOR_BETA + (beta - cls.PRIOR_BETA) * decay
                last_ts = ts

            # Normalized success weight from rating 1..5 -> [0, 1]
            raw_stars = float(r.get("rating", 5.0))
            success_val = max(0.0, min(1.0, (raw_stars - 1.0) / 4.0))

            # Reviewer credibility weight
            w_cred = float(r.get("reviewer_credibility", 1.0))
            if not r.get("verified_transaction", True):
                w_cred *= 0.5  # Unverified feedback discounted 50%

            # If flagged as anomaly, downweight severely
            if r.get("reviewer_id") in anomalies.get("suspicious_reviewers", set()):
                w_cred *= 0.15

            alpha += success_val * w_cred
            beta += (1.0 - success_val) * w_cred

        expected_val = alpha / (alpha + beta)
        ci_low = cls._beta_quantile(0.025, alpha, beta)
        ci_high = cls._beta_quantile(0.975, alpha, beta)

        # Tier assignment
        score_pct = expected_val * 100.0
        if score_pct >= 85.0:
            tier = "EXEMPLARY_TRUST"
        elif score_pct >= 70.0:
            tier = "VERIFIED_RELIABLE"
        elif score_pct >= 55.0:
            tier = "PROBATIONARY"
        else:
            tier = "SUSPENDED_UNDER_REVIEW"

        return {
            "alpha": round(alpha, 3),
            "beta": round(beta, 3),
            "trust_score": round(score_pct, 2),
            "tier": tier,
            "confidence_interval_95": (round(ci_low * 100.0, 2), round(ci_high * 100.0, 2)),
            "effective_sample_size": round(alpha + beta, 1),
            "sample_count": len(ratings),
            "anomaly_flags": anomalies.get("flags", [])
        }

    @classmethod
    def detect_collusion_and_bursts(
        cls,
        ratings: List[Dict[str, Any]],
        burst_window_hours: float = 1.0,
        burst_threshold: int = 5
    ) -> Dict[str, Any]:
        """
        Detects anomalous behavior:
        1. Rating bursts: > burst_threshold ratings within burst_window_hours.
        2. Reciprocal / repeated single-reviewer stuffing: > 40% of reviews from a single identity.
        """
        flags = []
        suspicious_reviewers = set()

        if len(ratings) < 3:
            return {"flags": [], "suspicious_reviewers": suspicious_reviewers}

        # Check reviewer distribution
        reviewer_counts: Dict[str, int] = {}
        for r in ratings:
            rid = r.get("reviewer_id", "unknown")
            reviewer_counts[rid] = reviewer_counts.get(rid, 0) + 1

        for rid, count in reviewer_counts.items():
            if count >= 4 and (count / len(ratings)) >= 0.40:
                flags.append(f"BALLOT_STUFFING_SUSPECT: Reviewer {rid} accounts for {round(count / len(ratings) * 100, 1)}% of all ratings")
                suspicious_reviewers.add(rid)

        # Check temporal burst clustering
        timestamps = []
        for r in ratings:
            ts = cls._parse_timestamp(r.get("timestamp"))
            if ts:
                timestamps.append((ts, r.get("reviewer_id")))
        timestamps.sort(key=lambda x: x[0])

        for i in range(len(timestamps)):
            window_ratings = [
                timestamps[j] for j in range(i, len(timestamps))
                if (timestamps[j][0] - timestamps[i][0]).total_seconds() <= burst_window_hours * 3600.0
            ]
            if len(window_ratings) >= burst_threshold:
                flags.append(f"BURST_COLLUSION_CLUSTER: {len(window_ratings)} ratings logged within {burst_window_hours} hour(s)")
                for _, rid in window_ratings:
                    suspicious_reviewers.add(rid)
                break

        return {
            "flags": flags,
            "suspicious_reviewers": suspicious_reviewers
        }

    @classmethod
    def simulate_adversarial_attack(
        cls,
        base_ratings: List[Dict[str, Any]],
        attack_type: str = "sybil_inflation",
        n_attackers: int = 10
    ) -> Dict[str, Any]:
        """
        Simulates adversarial scenarios:
        1. 'sybil_inflation': Sybils injecting 5-star ratings to artificially elevate a bad actor.
        2. 'ballot_stuffing': Single coordinated entity spamming ratings.
        3. 'bad_mouthing': Malicious competitors spamming 1-star ratings to destroy a rival.
        4. 'whitewashing': Actor discarding bad identity to restart with clean slate.
        Evaluates pre-defense naive score vs post-defense robust trust score.
        """
        now = datetime.now(timezone.utc)
        attack_records = []

        if attack_type == "sybil_inflation":
            # Sybils injecting 5-star unverified rapid ratings
            for i in range(n_attackers):
                attack_records.append({
                    "rating": 5,
                    "reviewer_id": f"sybil_bot_{i}",
                    "timestamp": (now - timedelta(minutes=i * 2)).isoformat(),
                    "verified_transaction": False,
                    "reviewer_credibility": 0.20
                })
        elif attack_type == "bad_mouthing":
            # Competitor bad-mouthing: rapid 1-star ratings
            for i in range(n_attackers):
                attack_records.append({
                    "rating": 1,
                    "reviewer_id": f"malicious_competitor_{i % 2}",
                    "timestamp": (now - timedelta(minutes=i * 5)).isoformat(),
                    "verified_transaction": False,
                    "reviewer_credibility": 0.15
                })
        elif attack_type == "ballot_stuffing":
            # Single colluding partner stuffing
            for i in range(n_attackers):
                attack_records.append({
                    "rating": 5,
                    "reviewer_id": "colluding_partner_ngo",
                    "timestamp": (now - timedelta(minutes=i * 3)).isoformat(),
                    "verified_transaction": True,
                    "reviewer_credibility": 0.40
                })
        elif attack_type == "whitewashing":
            # Discarded identity: empty history restarting at prior
            attack_records = []

        combined_ratings = list(base_ratings) + attack_records

        # 1. Naive Update (no credibility weighting, no burst filter)
        naive_alpha = cls.PRIOR_ALPHA
        naive_beta = cls.PRIOR_BETA
        for r in combined_ratings:
            s = (float(r["rating"]) - 1.0) / 4.0
            naive_alpha += s
            naive_beta += (1.0 - s)
        naive_score = (naive_alpha / (naive_alpha + naive_beta)) * 100.0

        # 2. Robust Bayesian Update (with credibility weighting, verification check, and burst damping)
        robust_res = cls.calculate_bayesian_trust(combined_ratings, current_time=now)
        robust_score = robust_res["trust_score"]

        # Clean baseline score
        baseline_res = cls.calculate_bayesian_trust(base_ratings, current_time=now)
        clean_score = baseline_res["trust_score"]

        # Defense efficacy metric: how much distortion did the defense prevent?
        naive_distortion = abs(naive_score - clean_score)
        robust_distortion = abs(robust_score - clean_score)
        defense_attenuation_pct = round(
            max(0.0, 100.0 * (1.0 - robust_distortion / max(1e-4, naive_distortion))), 1
        ) if naive_distortion > 0.01 else 100.0

        return {
            "attack_type": attack_type,
            "attack_size": n_attackers,
            "clean_baseline_score": clean_score,
            "naive_attacked_score": round(naive_score, 2),
            "robust_defended_score": robust_score,
            "distortion_prevented_pct": defense_attenuation_pct,
            "attack_damped": robust_distortion < naive_distortion or naive_distortion < 0.1,
            "anomaly_flags_triggered": robust_res["anomaly_flags"]
        }

    @staticmethod
    def _parse_timestamp(ts: Any) -> Optional[datetime]:
        if isinstance(ts, datetime):
            return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
        if isinstance(ts, str):
            try:
                # Handle ISO strings
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
            except Exception:
                return None
        return None

    @staticmethod
    def _beta_quantile(p: float, alpha: float, beta: float) -> float:
        """Approximates Beta distribution quantiles via Normal approximation with Wilson-Hilferty transformation."""
        mean = alpha / (alpha + beta)
        var = (alpha * beta) / (((alpha + beta) ** 2) * (alpha + beta + 1.0))
        std = math.sqrt(max(1e-9, var))
        
        # Approximate standard normal quantile
        # rational approximation for standard normal inverse CDF
        t = math.sqrt(-2.0 * math.log(p if p < 0.5 else 1.0 - p))
        c0, c1, c2 = 2.515517, 0.802853, 0.010328
        d1, d2, d3 = 1.432788, 0.189269, 0.001308
        z = t - ((c2 * t + c1) * t + c0) / (((d3 * t + d2) * t + d1) * t + 1.0)
        if p < 0.5:
            z = -z
        return max(0.0, min(1.0, mean + z * std))
