from pydantic import BaseModel, Field, field_validator
from typing import List, Dict

class ForecastRequest(BaseModel):
    historical_sales: List[float] = Field(..., description="Must not be empty and all values non-negative")
    promotional_budget: float = Field(..., ge=0, description="Must be non-negative")
    max_inventory_capacity: int = Field(..., gt=0, description="Must be greater than zero")

    @field_validator('historical_sales')
    @classmethod
    def validate_sales(cls, v):
        if not v:
            raise ValueError('historical_sales cannot be empty')
        if any(x < 0 for x in v):
            raise ValueError('All historical sales values must be non-negative')
        return v

class ForecastEngine:
    def predict_with_rules(self, req: ForecastRequest) -> Dict:
        avg_sales = sum(req.historical_sales) / len(req.historical_sales)
        raw_pred = avg_sales * 1.1 + (req.promotional_budget * 0.05)
        bounded_forecast = min(raw_pred, float(req.max_inventory_capacity))
        rule_triggered = raw_pred > req.max_inventory_capacity

        if rule_triggered:
            action = f"Cap production at {req.max_inventory_capacity} units. Demand ({raw_pred:.1f}) exceeds capacity."
        else:
            action = f"Target production to match projected demand: {bounded_forecast:.1f} units."

        return {
            "raw_forecast": round(raw_pred, 2),
            "final_forecast": round(bounded_forecast, 2),
            "rule_flag": rule_triggered,
            "actionable_recommendation": action
        }