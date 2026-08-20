import sqlite3
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.forecasting import ForecastEngine, ForecastRequest
from app.models.simulation import SimulationEngine, ScenarioInput
from app.models.governance import GovernanceEngine, DecisionReview

app = FastAPI(title="NexusIQ Decision Intelligence API")

# Add Production Concerns: CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_FILE = "business_data.db"

# Initialize Database for Persistent Storage
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS decision_reviews (
            decision_id TEXT PRIMARY KEY,
            approved BOOLEAN,
            reviewer_notes TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()
forecast_engine = ForecastEngine()

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/v1/forecast")
def run_forecast(req: ForecastRequest):
    forecast_res = forecast_engine.predict_with_rules(req)
    governed_res = GovernanceEngine.wrap_with_explainability(
        recommendation=forecast_res["actionable_recommendation"],
        confidence_score=0.82,
        factors={"capacity_limit": req.max_inventory_capacity, "rule_triggered": forecast_res["rule_flag"]}
    )
    return {"forecast": forecast_res, "governance": governed_res}

@app.post("/api/v1/simulate")
def run_scenario(scenario: ScenarioInput):
    return SimulationEngine.run_scenario(scenario)

@app.post("/api/v1/governance/review")
def review_decision(review: DecisionReview):
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO decision_reviews (decision_id, approved, reviewer_notes) VALUES (?, ?, ?)",
            (review.decision_id, review.approved, review.reviewer_notes)
        )
        conn.commit()
        conn.close()
        
        return {
            "decision_id": review.decision_id,
            "status": "APPROVED" if review.approved else "REJECTED",
            "notes": review.reviewer_notes,
            "persisted": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database insertion failed: {str(e)}")