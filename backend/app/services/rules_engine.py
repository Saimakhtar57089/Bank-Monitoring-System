import redis
from datetime import datetime, timedelta
from app.config import settings

redis_client = redis.from_url(settings.REDIS_URL)

class RuleResult:
    def __init__(self, triggered: bool, reason: str, points: int):
        self.triggered = triggered
        self.reason = reason
        self.points = points

async def check_rule_001(amount: int) -> RuleResult:
    threshold = 100000 * 100
    if amount > threshold:
        return RuleResult(True, "Amount exceeds ₹1,00,000", 20)
    return RuleResult(False, "", 0)

async def check_rule_002(account_id: str) -> RuleResult:
    key = f"velocity:{account_id}"
    count = redis_client.incr(key)
    if count == 1:
        redis_client.expire(key, 600)
    if count > 5:
        return RuleResult(True, f"More than 5 transactions from account {account_id} in 10 minutes", 15)
    return RuleResult(False, "", 0)

async def check_rule_003(account_id: str, country: str) -> RuleResult:
    key = f"usual_country:{account_id}"
    usual_country = redis_client.get(key)
    if not usual_country:
        redis_client.setex(key, timedelta(days=30), country)
        return RuleResult(False, "", 0)
    if usual_country.decode('utf-8') != country:
        return RuleResult(True, f"Transaction country {country} differs from usual {usual_country.decode('utf-8')}", 18)
    return RuleResult(False, "", 0)

async def check_rule_004(timestamp: datetime) -> RuleResult:
    hour = timestamp.hour
    if 1 <= hour < 4:
        return RuleResult(True, f"Transaction at odd hour ({hour}:00)", 12)
    return RuleResult(False, "", 0)

async def check_rule_005(merchant: str) -> RuleResult:
    key = f"merchant_velocity:{merchant}"
    count = redis_client.incr(key)
    if count == 1:
        redis_client.expire(key, 3600)
    if count >= 3:
        return RuleResult(True, f"Merchant {merchant} charged 3+ times in 1 hour", 10)
    return RuleResult(False, "", 0)

async def run_all_rules(transaction: dict) -> list[RuleResult]:
    results = []
    results.append(await check_rule_001(transaction['amount']))
    results.append(await check_rule_002(transaction['account_id']))
    results.append(await check_rule_003(transaction['account_id'], transaction['country']))
    results.append(await check_rule_004(transaction.get('timestamp', datetime.utcnow())))
    results.append(await check_rule_005(transaction['merchant']))
    return results
