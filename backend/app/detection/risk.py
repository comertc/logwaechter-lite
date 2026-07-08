def clamp_risk_score(score: int) -> int:
    return max(0, min(100, score))


def severity_for_score(score: int) -> str:
    score = clamp_risk_score(score)
    if score >= 70:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"
