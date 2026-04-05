# Finance Dashboard Backend

A REST API backend for a finance dashboard — built with Django REST Framework. Handles user management with role-based access, financial record tracking, and analytics. Nothing fancy in terms of dependencies, just solid, boring choices that work.

---

## What's in the stack

- **Python 3.10+** with **Django 4.2** and **Django REST Framework**
- **JWT auth** via SimpleJWT (stateless, no session nonsense)
- **SQLite** for development — swap to Postgres before you ship
- **django-filter** for query filtering

---

## Project layout

```
finance_backend/
├── core/                   # Project config, root URLs
├── apps/
│   ├── users/              # Auth, roles, permissions
│   ├── records/            # Financial records CRUD
│   └── dashboard/          # Analytics views
├── seed.py                 # Populates demo data
└── requirements.txt
```

---

## Getting started

```bash
pip install -r requirements.txt
python manage.py migrate
python seed.py
python manage.py runserver
```

That's it. The seed script creates three users across all three roles so you can test right away.

---

## Demo accounts

| Role    | Email                  | Password     |
|---------|------------------------|--------------|
| Admin   | admin@finance.dev      | admin1234    |
| Analyst | analyst@finance.dev    | analyst1234  |
| Viewer  | viewer@finance.dev     | viewer1234   |

---

## Authentication

Every protected endpoint expects a Bearer token:

```
Authorization: Bearer <access_token>
```

**Login:**
```
POST /api/auth/login/
{ "email": "admin@finance.dev", "password": "admin1234" }
```

Returns `access` + `refresh` tokens and the user profile.

**Refresh:**
```
POST /api/auth/refresh/
{ "refresh": "<refresh_token>" }
```

Access tokens expire after 8 hours. Refresh tokens last 7 days with rotation enabled.

---

## API

### Users *(admin only)*

```
GET    /api/users/          — list all users
POST   /api/users/          — create a user
GET    /api/users/me/       — your own profile (any role)
GET    /api/users/{id}/     — get a user by ID
PATCH  /api/users/{id}/     — update role or status
DELETE /api/users/{id}/     — deactivate (soft delete)
```

Create user body:
```json
{
  "email": "someone@example.com",
  "full_name": "Someone",
  "role": "analyst",
  "password": "securepass"
}
```

Valid roles: `viewer`, `analyst`, `admin`

---

### Financial Records

```
GET    /api/records/        — list records (filtered, paginated) — any auth user
POST   /api/records/        — create a record — analyst, admin
GET    /api/records/{id}/   — get one record — any auth user
PATCH  /api/records/{id}/   — update a record — analyst, admin
DELETE /api/records/{id}/   — soft-delete — admin only
```

Record body:
```json
{
  "amount": 2500.00,
  "record_type": "income",
  "category": "salary",
  "date": "2024-06-15",
  "description": "June paycheck"
}
```

`record_type` is either `income` or `expense`.

`category` options: `salary`, `freelance`, `investment`, `rent`, `utilities`, `food`, `transport`, `healthcare`, `education`, `entertainment`, `taxes`, `other`

**Filtering:**
```
?record_type=expense
?category=food
?date_from=2024-01-01&date_to=2024-06-30
?amount_min=100&amount_max=5000
?search=groceries
?ordering=-date
?page=2&page_size=10
```

---

### Dashboard Analytics

```
GET /api/dashboard/summary/               — totals: income, expenses, net balance
GET /api/dashboard/recent/?limit=10       — latest N records
GET /api/dashboard/categories/            — per-category breakdown (analyst+)
GET /api/dashboard/trends/monthly/?months=6   — monthly income vs expenses (analyst+)
GET /api/dashboard/trends/weekly/?weeks=8     — weekly income vs expenses (analyst+)
```

Example summary response:
```json
{
  "success": true,
  "data": {
    "total_income": "42500.00",
    "total_expenses": "18320.50",
    "net_balance": "24179.50",
    "total_records": 60
  }
}
```

---

## Who can do what

| Action | Viewer | Analyst | Admin |
|--------|--------|---------|-------|
| View records | ✅ | ✅ | ✅ |
| View summary & recent | ✅ | ✅ | ✅ |
| Create / update records | ❌ | ✅ | ✅ |
| Delete records | ❌ | ❌ | ✅ |
| Category & trend analytics | ❌ | ✅ | ✅ |
| Manage users | ❌ | ❌ | ✅ |

---

## Error responses

Every response — success or failure — uses the same envelope shape:

```json
{
  "success": false,
  "message": "Validation failed.",
  "errors": {
    "amount": ["Amount must be greater than zero."],
    "record_type": ["This field is required."]
  }
}
```

Standard HTTP status codes: `200`, `201`, `400`, `401`, `403`, `404`.

---

## A few notes on design choices

**SQLite in dev, Postgres in prod.** The schema works with both — just set `DATABASE_URL` and update the settings before deploying.

**Soft deletes only.** Nothing is hard-deleted. Records get `is_deleted=True`, users get `is_active=False`. Keeps the audit trail intact.

**Analysts can create and edit records.** The assumption is that analysts are the people actually entering transactions, not just reading them.

**No per-user record ownership.** Any analyst or admin can edit any record. Multi-tenant isolation wasn't a requirement, so it's not here.

**Decimal fields for amounts.** Uses `DECIMAL(14, 2)` rather than `FloatField` to avoid floating-point drift in financial data.
