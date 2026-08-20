import uuid
from pydantic import BaseModel

class DecisionReview(BaseModel):
    decision_id: str
    approved: bool
    reviewer_notes: str

class GovernanceEngine:
    @staticmethod
    def wrap_with_explainability(recommendation: str, confidence_score: float, factors: dict):
        requires_review = confidence_score < 0.85
        return {
            "decision_id": f"DEC-{uuid.uuid4().hex[:8]}",  # Stable, unique UUID
            "recommendation": recommendation,
            "confidence_score": confidence_score,
            "explainability_factors": factors,
            "requires_human_approval": requires_review,
            "status": "PENDING_REVIEW" if requires_review else "AUTO_APPROVED"
        }