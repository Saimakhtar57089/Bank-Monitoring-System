# Banking Transaction Monitoring Platform

A full-stack banking transaction monitoring system with real-time fraud detection, ML-based anomaly scoring, alert triage, and compliance reporting.

## Tech Stack

- **Frontend**: React.js (Vite) + Tailwind CSS
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL (primary) + Redis (caching/velocity counters)
- **ML**: scikit-learn (Isolation Forest for anomaly detection)
- **Auth**: JWT with Role-Based Access Control (RBAC)
- **Containerization**: Docker + docker-compose

## Features

### Backend
- User authentication & authorization (JWT + RBAC)
- Transaction ingestion and processing pipeline
- Rules engine (5 fraud detection rules)
- ML-based anomaly scoring (Isolation Forest)
- Alert management system
- Case management
- Analytics endpoints
- Synthetic data generation

### Frontend
- Dashboard with metrics and charts
- Alert queue with filtering and bulk actions
- Case management interface
- Analytics with visualizations
- Risk badges with severity levels

## Getting Started

### Prerequisites
- Docker
- docker-compose

### Installation

1. Clone the repository:
```bash
cd banking-monitor
```

2. Start all services:
```bash
docker-compose up --build
```

3. Wait for services to start (backend will automatically create the database tables and train the ML model if needed)

### Seed Data (Optional)
To load sample data:
```bash
docker-compose exec backend python -m app.utils.seed_data
```

## Default Credentials

| Email                | Password     | Role    |
|----------------------|--------------|---------|
| analyst@bank.com     | Test@1234    | Analyst |
| manager@bank.com     | Test@1234    | Manager |
| admin@bank.com       | Test@1234    | Admin   |

## Access

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Project Structure

```
banking-monitor/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── ml/
│   │   └── utils/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── context/
│   │   └── api/
│   ├── package.json
│   └── Dockerfile
└── docker-compose.yml
```
