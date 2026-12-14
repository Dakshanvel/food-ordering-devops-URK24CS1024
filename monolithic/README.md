# Online Food Ordering System – Modular Flask Architecture

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.0-black?logo=flask)
![Tests](https://img.shields.io/badge/Tests-29%20passing-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-85%25%2B-brightgreen)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)
![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-success?logo=githubactions)

A production‑ready Flask application for an online food ordering system, organized with a **modular architecture** using blueprints, a configuration module, and a clean project layout. All essential features are implemented, with comprehensive testing, Docker support, and CI/CD.

---

## 🎯 Improvements Implemented (27 Total)

### 🔴 Security Fixes (5)
| # | Issue | Fix |
|---|-------|-----|
| 1 | Hardcoded secret key | Moved to `SECRET_KEY` env var |
| 2 | SHA‑256 without salt | Werkzeug salted bcrypt (`generate_password_hash`) |
| 3 | SQL injection risk | Fixed `order_id` type (TEXT ↔ TEXT) |
| 4 | Admin check via email | Added `is_admin` boolean column |
| 5 | No CSRF protection | Flask‑WTF on all POST forms |

### 🟡 Code Quality (6)
| # | Improvement | Implementation |
|---|-------------|----------------|
| 6 | DB context manager | Flask `g` + `@teardown_appcontext` |
| 7 | Repeated DB boilerplate | `get_db()` helper |
| 8 | Inline templates | Extracted to `templates/*.html` |
| 9 | No input validation | Centralized validators (`app/utils/`) |
| 10 | Flash categories | Bootstrap alerts (success/error/info/warning) |
| 11 | Debug in production | Controlled by `FLASK_DEBUG` env var |

### 🟢 UX Enhancements (9)
| # | Feature | Details |
|---|---------|---------|
| 12 | Remember Me | 30‑day persistent session |
| 13 | Cart clear on logout | `session.pop('cart')` |
| 14 | Order confirmation | Flash with item summary + total |
| 15 | Case‑insensitive search | SQL `LOWER()` |
| 16 | Admin pagination | LIMIT/OFFSET (10 per page) |
| 17 | Delete Account | Cascade: orders → order_items → user |
| 18 | Restaurant/Food images | `image_url` columns + Unsplash placeholders |
| 19 | Order timestamps | `created_at` displayed in admin |
| 20 | Favicon | SVG emoji in base template |

### 📦 Structural Refactoring (7)
| # | Improvement | Files |
|---|-------------|-------|
| 21 | Modular package | `app/routes/`, `app/models/`, `app/utils/` |
| 22 | Config management | `config.py` (Dev/Prod/Test) |
| 23 | Env template | `.env.example` |
| 24 | Dev dependencies | `requirements-dev.txt` |
| 25 | Test suite | **29 tests** (auth, cart, orders, utils) |
| 26 | Containerization | `Dockerfile` + `docker-compose.yml` |
| 27 | CI/CD pipeline | `.github/workflows/ci.yml` |

---

## 🏗️ Architecture Overview

```
+-------------------+        +-----------------------+        +-----------------+
|   Browser / UI    |  <---> |   Flask Application   |  <---> |   SQLite DB      |
| (HTML, Bootstrap) |        | (app package)         |        | (food_ordering.db) |
+-------------------+        +-----------------------+        +-----------------+
                               |
                               |-- app/__init__.py  (factory)
                               |-- app/models/      (ORM‑style classes & init)
                               |-- app/routes/      (blueprints: auth, main, cart, orders, admin)
                               |-- app/utils/       (validation helpers)
                               |-- app/templates/   (Jinja2 templates)
                               |-- config.py        (environment configs)
```

---

## 📁 Project Layout

```
monolithic/
├─ README.md                     # This file
├─ monolithic architecture/       # Root of the Flask project
│   ├─ app/                      # Application package
│   │   ├─ __init__.py           # create_app factory
│   │   ├─ models/               # Database models and init logic
│   │   ├─ routes/               # Blueprint routes (auth, main, cart, orders, admin)
│   │   ├─ utils/                # Validation helpers
│   │   └─ templates/            # Jinja2 HTML templates
│   ├─ config.py                 # Config classes (dev, prod, testing)
│   ├─ run.py                    # Development entry‑point (`python run.py`)
│   ├─ wsgi.py                   # Production entry‑point for gunicorn
│   ├─ requirements.txt          # Production dependencies
│   ├─ requirements-dev.txt      # Development / testing dependencies
│   ├─ Dockerfile                # Build production container
│   ├─ docker-compose.yml        # Run app locally (dev & prod services)
│   ├─ .env.example              # Example environment variables
│   └─ tests/                    # Pytest suite (29 passing tests)
└─ .github/
    └─ workflows/ci.yml          # CI pipeline (lint → test → build)
```

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Flask 3.0.0 |
| **Database** | SQLite (file‑based) |
| **Templating** | Jinja2 + Bootstrap 5.3.3 |
| **Password Hashing** | `werkzeug.security.generate_password_hash` |
| **Containerisation** | Docker (gunicorn WSGI server) |
| **Testing** | pytest, pytest‑cov |
| **Linting/Formatting** | black, flake8, isort |
| **Static Typing** | mypy |

---

## 📋 Prerequisites

- Python 3.8+ (tested on 3.12)
- Docker (optional, for containerised run)
- `git` for cloning the repository

---

## 🚀 Quick Start (Development)

```bash
# 1. Clone the repository
git clone https://github.com/Dakshanvel/food-ordering-devops-URK24CS1024.git
cd "food-ordering-devops-URK24CS1024/monolithic architecture"

# 2. Create a virtual environment (recommended)
python -m venv venv && source venv/bin/activate   # on Windows: venv\Scripts\activate

# 3. Configure environment
cp .env.example .env
# Edit .env and set a strong SECRET_KEY for production

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the development server
python run.py
```

Open your browser at `http://127.0.0.1:5000`.

---

## 🐳 Running with Docker (Production‑like)

```bash
# Build and start the services
docker compose up --build
```

- The app will be available at `http://localhost:5000`.
- Use the `app-prod` service for the production configuration (environment variables from host).

### Production with Gunicorn (without Docker)

```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:app
```

---

## 🧪 Testing

```bash
# Run the full test suite with coverage
pytest tests/ -v --cov=app
```

All 29 tests pass (`~7.5s`). The suite covers:
- Authentication (register, login, logout, admin access)
- Main pages (home, search, restaurant, profile)
- Cart workflow (add, update, remove, checkout)
- Order processing (payment, tracking, history)
- Admin access control and dashboard
- Utility validation functions

---

## 📦 CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) automatically runs on every push/PR:

1. **Lint** – `black --check`, `isort --check-only`, `flake8`
2. **Test** – `pytest` with coverage (`--cov=app`)
3. **Build** – Docker image (on pushes to `main`)
4. **Deploy** – Placeholder step (customise for your platform)

---

## 🔐 Security Improvements

- Passwords stored using **Werkzeug's salted hash** (bcrypt via `generate_password_hash`)
- All SQL uses **parameterised queries** (no injection)
- CSRF protection via **Flask‑WTF** on all POST forms
- Session cookies signed with `SECRET_KEY` from environment
- Optional **"Remember Me"** extends session to 30 days
- Admin routes guarded by `is_admin` boolean (not email string)
- Input validation: length limits, email regex, quantity bounds

---

## 📂 Database Schema

```sql
-- users -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    address TEXT,
    is_admin BOOLEAN DEFAULT 0
);

-- restaurants -----------------------------------------------------
CREATE TABLE IF NOT EXISTS restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    cuisine TEXT,
    image_url TEXT
);

-- foods ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT,
    description TEXT,
    price REAL,
    image_url TEXT
);

-- orders ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT UNIQUE,
    user_id INTEGER,
    address TEXT,
    total REAL,
    status TEXT DEFAULT 'Received',
    payment_method TEXT,
    payment_status TEXT DEFAULT 'Pending',
    transaction_id TEXT,
    delivery_partner TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- order_items -----------------------------------------------------
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT,
    food_name TEXT,
    quantity INTEGER,
    price REAL
);
```

---

## 📖 API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/` | Home – list restaurants | No |
| GET/POST | `/register` | User registration | No |
| GET/POST | `/login` | User login ("Remember Me" optional) | No |
| GET | `/logout` | End session & clear cart | Yes |
| GET/POST | `/profile` | View / update profile, delete account | Yes |
| GET | `/restaurant/<id>` | Restaurant menu | No |
| POST | `/add/<food_id>` | Add item to cart | Yes |
| GET/POST | `/cart` | View / update cart | Yes |
| GET/POST | `/checkout` | Place order, address & payment | Yes |
| GET/POST | `/pay/<order_id>` | Simulated payment processing | Yes |
| GET | `/orders` | User order history | Yes |
| GET | `/track/<order_id>` | Order tracking | Yes |
| GET/POST | `/admin` | Delivery management dashboard (admin only) | Admin |

---

## 👤 Default Admin Account

- **Email:** `admin@food.com`
- **Password:** `admin123`
- Auto‑created on first run; accesses `/admin` dashboard.

---

## 📦 Future Enhancements

- Migrate to micro‑services architecture
- Integrate real payment gateway (Stripe, Razorpay)
- JWT‑based authentication for stateless APIs
- Real‑time order updates via WebSockets
- Deploy to cloud (AWS ECS, GCP Cloud Run, Azure)
- Expand test coverage & performance benchmarks

---

## 📄 License

Provided for educational purposes as part of the **URK24CS1024** coursework.

---

*Online Food Ordering System – Modular Flask Architecture*  
*Built with Flask, SQLite, Docker, and Bootstrap*