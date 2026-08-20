from __future__ import annotations

from dataclasses import dataclass
@dataclass(frozen=True)
class Valuation:
    midpoint: int
    low: int
    high: int
    score: float
    tier: str
    factors: list[dict[str, str | float]]

    def as_dict(self) -> dict[str, object]:
        return {
            "midpoint": self.midpoint,
            "low": self.low,
            "high": self.high,
            "score": round(self.score, 1),
            "tier": self.tier,
            "factors": self.factors,
        }


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _scale(value: float, poor: float, excellent: float) -> float:
    if poor == excellent:
        return 50.0
    return _clamp((value - poor) * 100 / (excellent - poor))


def _age_score(age: int) -> float:
    return _clamp(100 - abs(age - 27) * 8.5)


def _finish(score: float, factors: list[dict[str, str | float]]) -> Valuation:
    score = _clamp(score)
    midpoint = round(750_000 + 41_250_000 * (score / 100) ** 1.9, -4)
    uncertainty = 0.13 + (100 - score) / 1000
    low = round(max(750_000, midpoint * (1 - uncertainty)), -4)
    high = round(midpoint * (1 + uncertainty), -4)
    tier = (
        "Franchise cornerstone" if score >= 88 else
        "All-Star impact" if score >= 74 else
        "Everyday contributor" if score >= 56 else
        "Role player" if score >= 38 else
        "Depth option"
    )
    return Valuation(int(midpoint), int(low), int(high), score, tier, factors)


def estimate_batter(data: dict[str, float | int]) -> Valuation:
    pa = max(float(data["plate_appearances"]), 1)
    ops_score = _scale(float(data["ops"]), 0.58, 1.02)
    power_score = _scale(float(data["home_runs"]) * 600 / pa, 3, 42)
    contact_score = _scale(float(data["hits"]) * 600 / pa, 70, 185)
    walk_rate = float(data["walks"]) / pa
    strikeout_rate = float(data["strikeouts"]) / pa
    discipline_score = _clamp(_scale(walk_rate, 0.035, 0.15) * 0.55 + _scale(strikeout_rate, 0.33, 0.11) * 0.45)
    production_score = _scale((float(data["runs"]) + float(data["rbi"])) * 600 / pa, 45, 205)
    speed_score = _scale(float(data["stolen_bases"]) * 600 / pa, 0, 35)
    availability_score = _scale(pa, 120, 690)
    age_score = _age_score(int(data["age"]))

    core_score = (
        ops_score * 0.27 + power_score * 0.16 + contact_score * 0.11 +
        discipline_score * 0.12 + production_score * 0.12 + speed_score * 0.05 +
        0
    ) / 0.83
    # Small samples can produce extreme rate statistics. Shrink them until a
    # meaningful amount of playing time supports the performance.
    score = core_score * (0.55 + 0.35 * availability_score / 100) + availability_score * 0.07 + age_score * 0.03
    factors = [
        {"label": "Overall hitting", "value": round(ops_score, 1), "note": "OPS carries the most weight."},
        {"label": "Power", "value": round(power_score, 1), "note": "Home runs adjusted to 600 plate appearances."},
        {"label": "Plate discipline", "value": round(discipline_score, 1), "note": "Rewards walks and limits strikeouts."},
        {"label": "Availability", "value": round(availability_score, 1), "note": "Playing time adds confidence to the estimate."},
    ]
    return _finish(score, factors)


def estimate_pitcher(data: dict[str, float | int]) -> Valuation:
    innings = max(float(data["innings_pitched"]), 1)
    era_score = _scale(float(data["era"]), 6.2, 1.8)
    k9 = float(data["strikeouts"]) * 9 / innings
    bb9 = float(data["walks"]) * 9 / innings
    hr9 = float(data["home_runs_allowed"]) * 9 / innings
    strikeout_score = _scale(k9, 4.8, 13.5)
    control_score = _scale(bb9, 5.2, 1.1)
    damage_score = _scale(hr9, 2.2, 0.35)
    workload_score = _scale(innings, 25, 205)
    leverage_score = max(_scale(float(data["wins"]), 1, 18), _scale(float(data["saves"]), 0, 42))
    age_score = _age_score(int(data["age"]))

    score = (
        era_score * 0.28 + strikeout_score * 0.20 + control_score * 0.13 +
        damage_score * 0.11 + workload_score * 0.13 + leverage_score * 0.08 +
        age_score * 0.07
    )
    factors = [
        {"label": "Run prevention", "value": round(era_score, 1), "note": "ERA anchors the pitching estimate."},
        {"label": "Strikeout ability", "value": round(strikeout_score, 1), "note": f"Based on {k9:.1f} strikeouts per nine innings."},
        {"label": "Command", "value": round(control_score, 1), "note": f"Based on {bb9:.1f} walks per nine innings."},
        {"label": "Workload", "value": round(workload_score, 1), "note": "Innings measure durability and role."},
    ]
    return _finish(score, factors)
