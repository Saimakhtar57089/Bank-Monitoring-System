from app.services.rules_engine import run_all_rules, RuleResult
from app.services.ml_detector import get_anomaly_score
from app.models.alert import SeverityEnum

async def calculate_risk_score(transaction: dict) -> tuple[int, SeverityEnum, list[RuleResult]]:
    ml_score = await get_anomaly_score(transaction)
    base_score = int(ml_score * 60)
    
    rule_results = await run_all_rules(transaction)
    rule_points = sum(result.points for result in rule_results if result.triggered)
    
    total_score = min(100, base_score + rule_points)
    
    if total_score < 30:
        severity = SeverityEnum.low
    elif total_score < 60:
        severity = SeverityEnum.medium
    elif total_score < 80:
        severity = SeverityEnum.high
    else:
        severity = SeverityEnum.critical
    
    return total_score, severity, rule_results
