from pydantic import BaseModel, Field

class ScenarioInput(BaseModel):
    base_price: float = Field(..., ge=0, description="Base price in USD ($)")
    price_change_percent: float = Field(..., ge=-100, le=500, description="Percentage shift between -100% and 500%")
    marketing_spend_delta: float = Field(..., description="Change in marketing budget in USD ($)")
    price_elasticity: float = Field(default=-1.2, description="Configurable price elasticity coefficient")

class SimulationEngine:
    @staticmethod
    def run_scenario(data: ScenarioInput):
        demand_change_pct = data.price_elasticity * data.price_change_percent
        marketing_lift_pct = (data.marketing_spend_delta / 1000) * 2.5
        net_demand_change = demand_change_pct + marketing_lift_pct
        new_price = data.base_price * (1 + data.price_change_percent / 100)
        
        return {
            "simulated_price": round(new_price, 2),
            "projected_demand_shift_percent": round(net_demand_change, 2),
            "summary": f"A {data.price_change_percent}% price adjustment with ${data.marketing_spend_delta} spend change produces a net {net_demand_change:.2f}% volume shift."
        }