from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from datetime import datetime, timedelta
from app.database import get_db
from app.models.transaction import Transaction
from app.models.alert import Alert, SeverityEnum

router = APIRouter()

@router.get("/summary")
async def get_summary(db: AsyncSession = Depends(get_db)):
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    total_tx = await db.scalar(select(func.count(Transaction.id)).where(Transaction.timestamp >= seven_days_ago))
    total_alerts = await db.scalar(select(func.count(Alert.id)).where(Alert.created_at >= seven_days_ago))
    avg_risk = await db.scalar(select(func.avg(Alert.risk_score)).where(Alert.created_at >= seven_days_ago))
    
    flagged_rate = (total_alerts / total_tx * 100) if total_tx > 0 else 0
    
    return {
        "total_transactions_last_7_days": total_tx or 0,
        "total_alerts_last_7_days": total_alerts or 0,
        "flagged_rate": flagged_rate,
        "avg_risk_score": avg_risk or 0
    }

@router.get("/trends")
async def get_trends(db: AsyncSession = Depends(get_db)):
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    query = select(
        func.date(Alert.created_at).label("date"),
        func.count(case((Alert.severity == SeverityEnum.low, 1))).label("low"),
        func.count(case((Alert.severity == SeverityEnum.medium, 1))).label("medium"),
        func.count(case((Alert.severity == SeverityEnum.high, 1))).label("high"),
        func.count(case((Alert.severity == SeverityEnum.critical, 1))).label("critical")
    ).where(Alert.created_at >= thirty_days_ago).group_by(func.date(Alert.created_at)).order_by("date")
    
    result = await db.execute(query)
    return [{"date": r.date, "low": r.low, "medium": r.medium, "high": r.high, "critical": r.critical} for r in result]

@router.get("/top-accounts")
async def get_top_accounts(db: AsyncSession = Depends(get_db)):
    query = select(
        Transaction.account_id,
        func.count(Alert.id).label("alert_count")
    ).join(Alert, Alert.transaction_id == Transaction.id).group_by(Transaction.account_id).order_by(func.count(Alert.id).desc()).limit(10)
    
    result = await db.execute(query)
    return [{"account_id": r.account_id, "alert_count": r.alert_count} for r in result]

@router.get("/risk-distribution")
async def get_risk_distribution(db: AsyncSession = Depends(get_db)):
    buckets = [
        (0, 20), (20, 40), (40, 60), (60, 80), (80, 100)
    ]
    distribution = []
    for low, high in buckets:
        count = await db.scalar(select(func.count(Alert.id)).where(Alert.risk_score >= low, Alert.risk_score < high))
        distribution.append({"range": f"{low}-{high}", "count": count or 0})
    return distribution
