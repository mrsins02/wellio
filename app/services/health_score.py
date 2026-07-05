"""Health score computation (MCP Health Score tool logic).

A transparent, deterministic 0–100 score derived from modifiable lifestyle
factors in the passport. It is explicitly *not* a diagnosis — it exists to help
users see the effect of habits and track progress over time.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.core.constants import ActivityLevel, AlcoholUse, SmokingStatus
from app.database.models.health import HealthPassport


@dataclass(frozen=True, slots=True)
class ScoreResult:
    score: int
    explanation: str


_ACTIVITY_POINTS = {
    ActivityLevel.VERY_ACTIVE: 20,
    ActivityLevel.ACTIVE: 17,
    ActivityLevel.MODERATE: 13,
    ActivityLevel.LIGHT: 8,
    ActivityLevel.SEDENTARY: 3,
    ActivityLevel.UNKNOWN: 10,
}
_SMOKING_POINTS = {
    SmokingStatus.NEVER: 20,
    SmokingStatus.FORMER: 12,
    SmokingStatus.CURRENT: 2,
    SmokingStatus.UNKNOWN: 12,
}
_ALCOHOL_POINTS = {
    AlcoholUse.NONE: 15,
    AlcoholUse.OCCASIONAL: 12,
    AlcoholUse.REGULAR: 5,
    AlcoholUse.UNKNOWN: 10,
}


def compute_health_score(passport: HealthPassport) -> ScoreResult:
    """Return a 0–100 score with a short explanation of the main drivers."""
    factors: list[str] = []

    activity = _ACTIVITY_POINTS[passport.activity_level]
    smoking = _SMOKING_POINTS[passport.smoking]
    alcohol = _ALCOHOL_POINTS[passport.alcohol]

    # Sleep: best at 7–9h (max 20).
    sleep = 10
    if passport.sleep_hours is not None:
        hours = float(passport.sleep_hours)
        sleep = 20 if 7 <= hours <= 9 else max(4, 20 - int(abs(8 - hours) * 4))

    # BMI: best in 18.5–25 (max 25).
    bmi_points = 15
    if passport.bmi is not None:
        bmi = float(passport.bmi)
        if 18.5 <= bmi <= 25:
            bmi_points = 25
        elif 25 < bmi <= 30 or 17 <= bmi < 18.5:
            bmi_points = 16
        else:
            bmi_points = 8
            factors.append("BMI outside the healthy range")

    if passport.smoking is SmokingStatus.CURRENT:
        factors.append("current smoking")
    if passport.activity_level in (ActivityLevel.SEDENTARY, ActivityLevel.LIGHT):
        factors.append("low physical activity")

    score = min(100, activity + smoking + alcohol + sleep + bmi_points)
    if factors:
        explanation = "Main areas to improve: " + ", ".join(factors) + "."
    else:
        explanation = "Lifestyle factors look balanced; keep it up."
    return ScoreResult(score=score, explanation=explanation)
