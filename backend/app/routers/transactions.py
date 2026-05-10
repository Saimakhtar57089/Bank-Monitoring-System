from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models.transaction import Transaction
from app.models.alert import Alert
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services.risk_scorer import calculate_risk_score
from app.services.alert_manager import create_alert_if_needed
from faker import Faker
import random
from datetime import datetime, timedelta

router = APIRouter()
faker = Faker()

@router.post("/", response_model=TransactionResponse)
async def create_transaction(transaction: TransactionCreate, db: AsyncSession = Depends(get_db)):
    new_transaction = Transaction(**transaction.model_dump())
    db.add(new_transaction)
    await db.commit()
    await db.refresh(new_transaction)
    
    risk_score, severity, rule_results = await calculate_risk_score({
        **transaction.model_dump(),
        "timestamp": new_transaction.timestamp,
        "hour_of_day": new_transaction.timestamp.hour,
        "day_of_week": new_transaction.timestamp.weekday(),
        "transactions_last_hour": 1,
        "country_mismatch": 0,
        "is_new_device": 0
    })
    
    await create_alert_if_needed(db, new_transaction, rule_results, risk_score, severity)
    return new_transaction

@router.get("/", response_model=List[TransactionResponse])
async def get_transactions(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction).offset(skip).limit(limit))
    return result.scalars().all()

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction).where(Transaction.id == transaction_id))
    transaction = result.scalar_one_or_none()
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.post("/simulate")
async def simulate_transactions(db: AsyncSession = Depends(get_db)):
    merchants = ["Amazon", "Flipkart", "Swiggy", "Zomato", "Paytm", "PhonePe", "Netflix", "Spotify", "Apple", "Google"]
    categories = ["Shopping", "Food", "Entertainment", "Tech", "Travel"]
    countries = ["India", "USA", "UK", "Canada", "Australia"]
    
    for _ in range(50):
        account_id = f"ACC{random.randint(1000, 9999)}"
        amount = random.randint(100 * 100, 50000 * 100)
        merchant = random.choice(merchants)
        category = random.choice(categories)
        country = random.choice(countries)
        ip_address = faker.ipv4()
        device_id = faker.uuid4()
        
        new_transaction = Transaction(
            account_id=account_id,
            amount=amount,
            merchant=merchant,
            category=category,
            country=country,
            ip_address=ip_address,
            device_id=device_id,
            timestamp=datetime.utcnow() - timedelta(minutes=random.randint(0, 1440))
        )
        db.add(new_transaction)
    await db.commit()
    return {"message": "Simulated 50 transactions"}
