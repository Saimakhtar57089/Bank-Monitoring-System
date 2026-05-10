from sqlalchemy.ext.asyncio import AsyncSession
from app.models.alert import Alert
from app.models.transaction import Transaction
from app.schemas.alert import AlertCreate
from app.services.risk_scorer import calculate_risk_score
from app.services.rules_engine import RuleResult

async def create_alert_if_needed(db: AsyncSession, transaction: Transaction, rule_results: list[RuleResult], risk_score: int, severity) -> Alert | None:
    if risk_score < 30:
        return None
    triggered_rules = [r.reason for r in rule_results if r.triggered]
    alert_type = "Risk detected" if len(triggered_rules) == 0 else "; ".join(triggered_rules)
    alert = Alert(
        transaction_id=transaction.id,
        alert_type=alert_type,
        severity=severity,
        risk_score=risk_score,
        rule_triggered=alert_type
    )
    db.add(alert)
    await db.commit()
    await db.refresh(alert)
    return alert
