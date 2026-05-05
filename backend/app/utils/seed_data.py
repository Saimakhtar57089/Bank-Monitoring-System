import asyncio
import sys
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from faker import Faker
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import engine, AsyncSessionLocal
from app.models.user import User, RoleEnum
from app.models.transaction import Transaction, TransactionStatusEnum
from app.models.alert import Alert, SeverityEnum, AlertStatusEnum
from app.models.case import Case, CaseStatusEnum
from app.utils.auth import get_password_hash

faker = Faker()

async def seed_data():
    async with AsyncSessionLocal() as db:
        # Check if users already exist
        existing_users = await db.execute(select(User))
        if existing_users.scalars().all():
            print("Users already exist, skipping user creation")
        else:
            users = [
                User(email="analyst@bank.com", hashed_password=get_password_hash("Test@1234"), role=RoleEnum.analyst),
                User(email="manager@bank.com", hashed_password=get_password_hash("Test@1234"), role=RoleEnum.manager),
                User(email="admin@bank.com", hashed_password=get_password_hash("Test@1234"), role=RoleEnum.admin)
            ]
            for user in users:
                db.add(user)
            await db.commit()
            print("Users created successfully!")
        
        merchants = ["Amazon", "Flipkart", "Swiggy", "Zomato", "Paytm", "PhonePe", "Netflix", "Spotify", "Apple", "Google", "Reliance Digital", "Croma", "Myntra"]
        categories = ["Shopping", "Food", "Entertainment", "Tech", "Travel", "Healthcare"]
        countries = ["India", "USA", "UK", "Canada", "Australia"]
        account_ids = [f"ACC{1000+i}" for i in range(20)]
        
        transactions = []
        alerts = []
        
        for i in range(500):
            is_anomalous = i < 80
            account_id = random.choice(account_ids)
            if is_anomalous:
                amount = random.randint(100000 * 100, 500000 * 100)
            else:
                amount = random.randint(100 * 100, 50000 * 100)
            
            merchant = random.choice(merchants)
            category = random.choice(categories)
            country = random.choice(countries) if is_anomalous else "India"
            ip_address = faker.ipv4()
            device_id = faker.uuid4()
            if is_anomalous:
                hour = random.randint(1,4)
            else:
                hour = random.randint(8,22)
            timestamp = datetime.utcnow() - timedelta(days=random.randint(0,30), hours=hour, minutes=random.randint(0,59))
            
            tx = Transaction(
                account_id=account_id,
                amount=amount,
                merchant=merchant,
                category=category,
                country=country,
                ip_address=ip_address,
                device_id=device_id,
                timestamp=timestamp,
                status=TransactionStatusEnum.flagged if is_anomalous else TransactionStatusEnum.normal
            )
            transactions.append(tx)
            db.add(tx)
        
        await db.commit()
        
        for i, tx in enumerate(transactions):
            if i < 80:
                risk_score = random.randint(30, 100)
                if risk_score < 30:
                    severity = SeverityEnum.low
                elif risk_score < 60:
                    severity = SeverityEnum.medium
                elif risk_score < 80:
                    severity = SeverityEnum.high
                else:
                    severity = SeverityEnum.critical
                alert = Alert(
                    transaction_id=tx.id,
                    alert_type="Suspicious activity",
                    severity=severity,
                    risk_score=risk_score,
                    rule_triggered="Rule triggered",
                    status=random.choice([AlertStatusEnum.open, AlertStatusEnum.reviewing])
                )
                alerts.append(alert)
                db.add(alert)
        
        await db.commit()
        
        case = Case(
            title="Sample Case",
            description="This is a sample case",
            status=CaseStatusEnum.open,
            created_by=1,
            alert_ids=[a.id for a in alerts[:5]] if alerts else []
        )
        db.add(case)
        await db.commit()
        
        print("Seed data created successfully!")

if __name__ == "__main__":
    asyncio.run(seed_data())
