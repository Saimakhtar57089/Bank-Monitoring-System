from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
from enum import Enum
import random

# Configuration
SECRET_KEY = "test-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Enums
class RoleEnum(str, Enum):
    analyst = "analyst"
    manager = "manager"
    admin = "admin"

class TransactionStatusEnum(str, Enum):
    normal = "normal"
    flagged = "flagged"
    blocked = "blocked"

class SeverityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class AlertStatusEnum(str, Enum):
    open = "open"
    reviewing = "reviewing"
    dismissed = "dismissed"
    escalated = "escalated"

class CaseStatusEnum(str, Enum):
    open = "open"
    investigating = "investigating"
    closed = "closed"

# Pydantic Models
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str
    role: RoleEnum

class UserResponse(UserBase):
    id: int
    role: RoleEnum
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None

class TransactionBase(BaseModel):
    account_id: str
    amount: int
    currency: str = "INR"
    merchant: str
    category: Optional[str] = None
    country: str
    ip_address: Optional[str] = None
    device_id: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    timestamp: datetime
    status: TransactionStatusEnum

class AlertBase(BaseModel):
    transaction_id: int
    alert_type: str
    severity: SeverityEnum
    risk_score: int
    rule_triggered: Optional[str] = None

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    status: Optional[AlertStatusEnum] = None
    assigned_to: Optional[int] = None

class AlertResponse(AlertBase):
    id: int
    status: AlertStatusEnum
    assigned_to: Optional[int] = None
    created_at: datetime
    transaction: Optional[TransactionResponse] = None

class CaseBase(BaseModel):
    title: str
    description: Optional[str] = None
    alert_ids: Optional[List[int]] = None

class CaseCreate(CaseBase):
    pass

class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CaseStatusEnum] = None
    notes: Optional[str] = None
    alert_ids: Optional[List[int]] = None

class CaseResponse(CaseBase):
    id: int
    status: CaseStatusEnum
    created_by: int
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

# In-memory "databases"
fake_users_db = {}
fake_transactions_db = []
fake_alerts_db = []
fake_cases_db = []
next_user_id = 1
next_transaction_id = 1
next_alert_id = 1
next_case_id = 1

# Password hashing with bcrypt directly
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# Helper functions
def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def get_password_hash(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(
        password.encode('utf-8'),
        salt
    ).decode('utf-8')

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = fake_users_db.get(token_data.email)
    if user is None:
        raise credentials_exception
    return user

# FastAPI app
app = FastAPI(title="Simple Banking Monitor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create test data on startup
@app.on_event("startup")
async def startup_event():
    global next_user_id, next_transaction_id, next_alert_id, next_case_id
    
    # Create test users
    test_users = [
        ("analyst@bank.com", "Test@1234", RoleEnum.analyst),
        ("manager@bank.com", "Test@1234", RoleEnum.manager),
        ("admin@bank.com", "Test@1234", RoleEnum.admin)
    ]
    for email, password, role in test_users:
        fake_users_db[email] = {
            "id": next_user_id,
            "email": email,
            "hashed_password": get_password_hash(password),
            "role": role,
            "created_at": datetime.utcnow()
        }
        next_user_id += 1
    print("Test users created!")
    
    # Create transactions
    merchants = ["Amazon", "Flipkart", "Swiggy", "Zomato", "Paytm", "PhonePe", "Netflix", "Spotify", "Apple", "Google"]
    categories = ["Shopping", "Food", "Entertainment", "Tech", "Travel"]
    countries = ["India", "USA", "UK", "Canada", "Australia"]
    account_ids = [f"ACC{1000+i}" for i in range(20)]
    
    for i in range(100):
        is_anomalous = i < 20
        account_id = random.choice(account_ids)
        amount = random.randint(100*100, 50000*100) if not is_anomalous else random.randint(100000*100, 500000*100)
        merchant = random.choice(merchants)
        category = random.choice(categories)
        country = random.choice(countries) if is_anomalous else "India"
        ip_address = f"192.168.1.{random.randint(1,255)}"
        device_id = f"DEV{random.randint(1000, 9999)}"
        timestamp = datetime.utcnow() - timedelta(days=random.randint(0, 30))
        
        tx = {
            "id": next_transaction_id,
            "account_id": account_id,
            "amount": amount,
            "currency": "INR",
            "merchant": merchant,
            "category": category,
            "country": country,
            "ip_address": ip_address,
            "device_id": device_id,
            "timestamp": timestamp,
            "status": TransactionStatusEnum.flagged if is_anomalous else TransactionStatusEnum.normal
        }
        fake_transactions_db.append(tx)
        next_transaction_id += 1
    
    # Create alerts
    for i in range(20):
        tx = fake_transactions_db[i]
        risk_score = random.randint(30, 100)
        if risk_score < 30:
            severity = SeverityEnum.low
        elif risk_score < 60:
            severity = SeverityEnum.medium
        elif risk_score < 80:
            severity = SeverityEnum.high
        else:
            severity = SeverityEnum.critical
        alert = {
            "id": next_alert_id,
            "transaction_id": tx["id"],
            "alert_type": "Suspicious activity detected",
            "severity": severity,
            "risk_score": risk_score,
            "rule_triggered": "Rule 001 - Amount exceeded",
            "status": random.choice([AlertStatusEnum.open, AlertStatusEnum.reviewing]),
            "assigned_to": None,
            "created_at": datetime.utcnow() - timedelta(days=random.randint(0, 10)),
            "transaction": tx
        }
        fake_alerts_db.append(alert)
        next_alert_id += 1
    
    # Create a case
    fake_cases_db.append({
        "id": next_case_id,
        "title": "Suspicious Activity - ACC1000",
        "description": "Multiple high-value transactions from the same account",
        "status": CaseStatusEnum.open,
        "created_by": 1,
        "alert_ids": [a["id"] for a in fake_alerts_db[:5]],
        "notes": None,
        "created_at": datetime.utcnow(),
        "updated_at": None
    })
    next_case_id += 1
    
    print("Test data created!")

# Auth Routes
@app.post("/auth/register", response_model=UserResponse)
async def register(user: UserCreate):
    if user.email in fake_users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_pwd = get_password_hash(user.password)
    new_user = {
        "id": next_user_id,
        "email": user.email,
        "hashed_password": hashed_pwd,
        "role": user.role,
        "created_at": datetime.utcnow()
    }
    fake_users_db[user.email] = new_user
    return new_user

@app.post("/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/auth/me", response_model=UserResponse)
async def read_users_me(current_user: dict = Depends(get_current_user)):
    return current_user

# Transactions Routes
@app.get("/transactions/", response_model=List[TransactionResponse])
async def get_transactions(skip: int = 0, limit: int = 100):
    return fake_transactions_db[skip: skip+limit]

@app.get("/transactions/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: int):
    tx = next((t for t in fake_transactions_db if t["id"] == transaction_id), None)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx

@app.post("/transactions/", response_model=TransactionResponse)
async def create_transaction(transaction: TransactionCreate):
    global next_transaction_id
    new_tx = {
        "id": next_transaction_id,
        **transaction.dict(),
        "timestamp": datetime.utcnow(),
        "status": TransactionStatusEnum.normal
    }
    fake_transactions_db.append(new_tx)
    next_transaction_id += 1
    return new_tx

# Alerts Routes
@app.get("/alerts/", response_model=List[AlertResponse])
async def get_alerts(
    severity: SeverityEnum | None = None,
    status: AlertStatusEnum | None = None,
    skip: int = 0, limit: int = 100
):
    alerts = fake_alerts_db
    if severity:
        alerts = [a for a in alerts if a["severity"] == severity]
    if status:
        alerts = [a for a in alerts if a["status"] == status]
    return alerts

@app.get("/alerts/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int):
    alert = next((a for a in fake_alerts_db if a["id"] == alert_id), None)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert

@app.patch("/alerts/{alert_id}", response_model=AlertResponse)
async def update_alert(alert_id: int, alert_update: AlertUpdate):
    alert = next((a for a in fake_alerts_db if a["id"] == alert_id), None)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    for field, value in alert_update.dict(exclude_unset=True).items():
        alert[field] = value
    return alert

# Cases Routes
@app.get("/cases/", response_model=List[CaseResponse])
async def get_cases(status: CaseStatusEnum | None = None):
    if status:
        return [c for c in fake_cases_db if c["status"] == status]
    return fake_cases_db

@app.post("/cases/", response_model=CaseResponse)
async def create_case(case: CaseCreate, current_user: dict = Depends(get_current_user)):
    global next_case_id
    new_case = {
        "id": next_case_id,
        **case.dict(),
        "status": CaseStatusEnum.open,
        "created_by": current_user["id"],
        "notes": None,
        "created_at": datetime.utcnow(),
        "updated_at": None
    }
    fake_cases_db.append(new_case)
    next_case_id += 1
    return new_case

@app.get("/cases/{case_id}", response_model=CaseResponse)
async def get_case(case_id: int):
    case = next((c for c in fake_cases_db if c["id"] == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@app.patch("/cases/{case_id}", response_model=CaseResponse)
async def update_case(case_id: int, case_update: CaseUpdate):
    case = next((c for c in fake_cases_db if c["id"] == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    for field, value in case_update.dict(exclude_unset=True).items():
        case[field] = value
    case["updated_at"] = datetime.utcnow()
    return case

# Analytics Routes
@app.get("/analytics/summary")
async def get_summary():
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    total_tx = sum(1 for t in fake_transactions_db if t["timestamp"] >= seven_days_ago)
    total_alerts = sum(1 for a in fake_alerts_db if a["created_at"] >= seven_days_ago)
    avg_risk_score = sum(a["risk_score"] for a in fake_alerts_db) / len(fake_alerts_db) if fake_alerts_db else 0
    flagged_rate = (total_alerts / total_tx * 100) if total_tx > 0 else 0
    return {
        "total_transactions_last_7_days": total_tx,
        "total_alerts_last_7_days": total_alerts,
        "flagged_rate": flagged_rate,
        "avg_risk_score": avg_risk_score
    }

@app.get("/analytics/trends")
async def get_trends():
    # Simplified trends
    trends = []
    for i in range(7):
        date = datetime.utcnow() - timedelta(days=i)
        trends.append({
            "date": date.strftime("%Y-%m-%d"),
            "low": random.randint(0,3),
            "medium": random.randint(0,4),
            "high": random.randint(0,2),
            "critical": random.randint(0,1)
        })
    return list(reversed(trends))

@app.get("/analytics/top-accounts")
async def get_top_accounts():
    accounts = {}
    for tx in fake_transactions_db:
        if tx["account_id"] not in accounts:
            accounts[tx["account_id"]] = 0
        for alert in fake_alerts_db:
            if alert["transaction_id"] == tx["id"]:
                accounts[tx["account_id"]] +=1
    sorted_accounts = sorted(accounts.items(), key=lambda x: x[1], reverse=True)[:10]
    return [{"account_id": acc, "alert_count": cnt} for acc, cnt in sorted_accounts if cnt > 0]

@app.get("/analytics/risk-distribution")
async def get_risk_distribution():
    buckets = {
        "0-20": 0,
        "20-40": 0,
        "40-60": 0,
        "60-80": 0,
        "80-100": 0
    }
    for alert in fake_alerts_db:
        score = alert["risk_score"]
        if score < 20:
            buckets["0-20"] += 1
        elif score < 40:
            buckets["20-40"] += 1
        elif score < 60:
            buckets["40-60"] += 1
        elif score < 80:
            buckets["60-80"] += 1
        else:
            buckets["80-100"] += 1
    return [{"range": k, "count": v} for k, v in buckets.items()]

@app.get("/")
async def root():
    return {"message": "Simple Banking Monitor"}
