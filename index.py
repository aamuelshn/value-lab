from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.valuation import estimate_batter, estimate_pitcher

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"

app = FastAPI(title="Diamond Value Lab", version="1.0.0")


class BatterProfile(BaseModel):
    role: Literal["batter"]
    age: int = Field(ge=18, le=45)
    plate_appearances: int = Field(ge=1, le=800)
    hits: int = Field(ge=0, le=300)
    home_runs: int = Field(ge=0, le=80)
    runs: int = Field(ge=0, le=220)
    rbi: int = Field(ge=0, le=220)
    walks: int = Field(ge=0, le=250)
    strikeouts: int = Field(ge=0, le=300)
    stolen_bases: int = Field(ge=0, le=100)
    ops: float = Field(ge=0.3, le=1.5)


class PitcherProfile(BaseModel):
    role: Literal["pitcher"]
    age: int = Field(ge=18, le=48)
    games: int = Field(ge=1, le=100)
    innings_pitched: float = Field(gt=0, le=350)
    era: float = Field(ge=0, le=15)
    strikeouts: int = Field(ge=0, le=400)
    walks: int = Field(ge=0, le=200)
    home_runs_allowed: int = Field(ge=0, le=80)
    wins: int = Field(ge=0, le=30)
    saves: int = Field(ge=0, le=70)


@app.get("/")
def home() -> FileResponse:
    return FileResponse(PUBLIC / "index.html")


@app.get("/{asset}", include_in_schema=False)
def asset(asset: str) -> FileResponse:
    if asset not in {"app.js", "styles.css"}:
        raise HTTPException(status_code=404)
    return FileResponse(PUBLIC / asset)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/estimate")
def estimate(profile: BatterProfile | PitcherProfile) -> dict[str, object]:
    data = profile.model_dump()
    result = estimate_batter(data) if profile.role == "batter" else estimate_pitcher(data)
    return {
        "role": profile.role,
        "estimate": result.as_dict(),
        "disclaimer": "Illustrative annual value only—not a contract forecast or financial recommendation.",
    }
