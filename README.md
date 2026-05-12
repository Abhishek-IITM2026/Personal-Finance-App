# FinTrack AI - Personal Finance Dashboard

FinTrack AI is a full-stack personal finance dashboard built for the Application Development placement-preparation requirements. It includes secure authentication, token-protected REST APIs, transaction CRUD, computed analytics, and AI-style spending insights in a polished Vue interface.

## Features

- User registration and login with JWT access tokens
- Flask, SQLAlchemy, Flask-Security-compatible user models, and SQLite
- Protected REST APIs for authenticated users
- Full transaction CRUD: create, read, update, delete
- Dashboard KPIs for income, expenses, savings, and savings rate
- Budget studio with category limits, usage tracking, and over-budget alerts
- Goal vault for savings missions with progress tracking and quick contributions
- Recurring money automation for monthly income, rent, SIPs, subscriptions, and bills
- Scenario simulator for what-if savings projections
- CSV export for transaction records
- Interactive finance visualizations for cashflow, pressure, and category spending
- AI-style finance coach generated from transactions, budgets, and goals
- Responsive VueJS frontend with Axios API integration
- Sample data loader for demos and evaluation

## Tech Stack

Backend:
- Flask
- SQLAlchemy
- Flask-Security-Too
- Flask-JWT-Extended
- Flask-CORS
- SQLite

Frontend:
- VueJS 3
- Vue Router
- Axios
- Vite

## Installation

Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Frontend:
```bash
cd frontend
npm install
npm run serve
```

Open the app at `http://127.0.0.1:5173`. The backend runs at `http://127.0.0.1:5000`.

## Environment Variables

Optional backend variables:

```bash
DATABASE_URL=sqlite:///finance.db
JWT_SECRET_KEY=change-me
SECRET_KEY=change-me-too
SECURITY_PASSWORD_SALT=change-this-salt
```

Optional frontend variable:

```bash
VITE_API_URL=http://127.0.0.1:5000/api
```

## API Documentation

All protected endpoints require:

```http
Authorization: Bearer <access_token>
```

### Auth

`POST /api/auth/register`

Request:
```json
{
  "name": "Aarav Sharma",
  "email": "aarav@example.com",
  "password": "secret123"
}
```

Response: `201 Created`
```json
{
  "message": "User registered",
  "token": "jwt-token",
  "user": {
    "id": 1,
    "name": "Aarav Sharma",
    "email": "aarav@example.com",
    "created_at": "2026-05-12T10:00:00"
  }
}
```

`POST /api/auth/login`

Request:
```json
{
  "email": "aarav@example.com",
  "password": "secret123"
}
```

`GET /api/auth/me`

Returns the currently authenticated user.

### Transactions

`GET /api/transactions`

Returns all transactions owned by the authenticated user.

`POST /api/transactions`

Request:
```json
{
  "title": "Groceries",
  "amount": 3500,
  "category": "Food",
  "type": "expense",
  "note": "Weekly grocery run",
  "transaction_date": "2026-05-12"
}
```

`PUT /api/transactions/<id>`

Updates any transaction fields for the authenticated owner.

`DELETE /api/transactions/<id>`

Deletes a transaction for the authenticated owner.

### Budgets

`GET /api/budgets`

Returns all budgets with current-month spend, remaining amount, usage percentage, and status.

`POST /api/budgets`

Request:
```json
{
  "category": "Food",
  "limit_amount": 12000,
  "period": "monthly",
  "color": "#3b82f6"
}
```

`PUT /api/budgets/<id>`

Updates category, limit, period, or color.

`DELETE /api/budgets/<id>`

Deletes a budget.

### Goals

`GET /api/goals`

Returns savings goals with computed progress.

`POST /api/goals`

Request:
```json
{
  "name": "Emergency Fund",
  "target_amount": 300000,
  "current_amount": 95000,
  "target_date": "2026-12-31",
  "priority": "high"
}
```

`PUT /api/goals/<id>`

Updates goal details or contribution progress.

`DELETE /api/goals/<id>`

Deletes a goal.

### Recurring Money

`GET /api/recurring`

Returns scheduled recurring transactions.

`POST /api/recurring`

Request:
```json
{
  "title": "Rent",
  "amount": 28000,
  "category": "Housing",
  "type": "expense",
  "frequency": "monthly",
  "next_date": "2026-06-01"
}
```

`PUT /api/recurring/<id>`

Updates a recurring rule.

`POST /api/recurring/<id>/apply`

Creates a transaction from the recurring rule and advances its next date.

`DELETE /api/recurring/<id>`

Deletes a recurring rule.

### Analytics

`GET /api/summary`

Returns income, expenses, savings, savings rate, finance health score, runway, budget pressure, goal progress, recurring load, category totals, monthly trend, and transaction count.

`GET /api/ai-insights`

Returns personalized recommendations generated from the user's transactions, budgets, and goals.

### Health

`GET /api/health`

Returns service status for quick backend checks.

## Project Structure

```text
backend/
  app/
    models/
    routes/
  run.py
  requirements.txt
frontend/
  src/
    router/
    services/
    views/
  package.json
  vite.config.js
```

## Submission Notes

This repository is designed to be pushed publicly to GitHub as a placement-preparation project. It demonstrates full-stack application development, REST API design, authentication, token security, CRUD operations, and a professional frontend experience.
