from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import uvicorn
import os

from database import init_db, insert_reading, get_latest, get_history
from risk_scoring import compute_risk
from notifications import send_hazard_alert

app = FastAPI(title="IoT Water Monitor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


class SensorDataInput(BaseModel):
    ph: float = Field(..., ge=0, le=14, description="pH value (0–14)")
    tds: float = Field(..., ge=0, description="Total Dissolved Solids in ppm")
    turbidity: float = Field(..., ge=0, description="Turbidity in NTU")
    temperature: float = Field(..., description="Temperature in Celsius")


class SensorReading(BaseModel):
    id: int
    ph: float
    tds: float
    turbidity: float
    temperature: float
    risk_score: float
    risk_level: str
    alert_sent: bool
    created_at: str


@app.get("/api/healthz")
def health_check():
    return {"status": "ok"}


@app.post("/api/sensor-data", response_model=SensorReading)
def submit_sensor_data(data: SensorDataInput):
    risk_score, risk_level = compute_risk(
        data.ph, data.tds, data.turbidity, data.temperature
    )

    alert_sent = False
    if risk_level == "HAZARDOUS":
        alert_sent = send_hazard_alert(
            data.ph, data.tds, data.turbidity, data.temperature, risk_score
        )

    row = insert_reading(
        data.ph,
        data.tds,
        data.turbidity,
        data.temperature,
        risk_score,
        risk_level,
        alert_sent,
    )

    return SensorReading(
        id=row["id"],
        ph=row["ph"],
        tds=row["tds"],
        turbidity=row["turbidity"],
        temperature=row["temperature"],
        risk_score=row["risk_score"],
        risk_level=row["risk_level"],
        alert_sent=bool(row["alert_sent"]),
        created_at=row["created_at"],
    )


@app.get("/api/sensor-data", response_model=List[SensorReading])
def get_sensor_history(limit: int = 50):
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 500")
    rows = get_history(limit)
    return [
        SensorReading(
            id=r["id"],
            ph=r["ph"],
            tds=r["tds"],
            turbidity=r["turbidity"],
            temperature=r["temperature"],
            risk_score=r["risk_score"],
            risk_level=r["risk_level"],
            alert_sent=bool(r["alert_sent"]),
            created_at=r["created_at"],
        )
        for r in rows
    ]


@app.get("/api/sensor-data/latest", response_model=SensorReading)
def get_latest_sensor_data():
    row = get_latest()
    if not row:
        raise HTTPException(status_code=404, detail="No sensor data yet")
    return SensorReading(
        id=row["id"],
        ph=row["ph"],
        tds=row["tds"],
        turbidity=row["turbidity"],
        temperature=row["temperature"],
        risk_score=row["risk_score"],
        risk_level=row["risk_level"],
        alert_sent=bool(row["alert_sent"]),
        created_at=row["created_at"],
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
