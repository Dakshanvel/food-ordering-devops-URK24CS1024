# Online Food Ordering System – Modular Flask Architecture

A production‑ready Flask application for an online food ordering system, now organized with a **modular architecture** using blueprints, a configuration module, and a clean project layout. All essential features are implemented, with comprehensive testing, Docker support, and CI/CD.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **User Management** | Registration, login, logout, profile management with secure password hashing (Werkzeug `generate_password_hash`). |
| **Restaurant Management** | Browse restaurants, filter by cuisine, case‑insensitive search. |
| **Menu Management** | View food items with descriptions, prices, and optional images per restaurant. |
| **Shopping Cart** | Add/remove items, update quantities (1‑100), view total, persistent per‑session. |
| **Order Management** | Place orders, generate unique `FOOD<UUID>` IDs, order history. |
| **Payment Management** | Multiple payment methods (UPI, Card, COD), simulated transaction IDs. |
| **Order Tracking** | Real‑time status with visual progress bar. |
| **Delivery Management** | Admin dashboard for partner assignment and status updates with pagination. |
| **Configuration** | `config.py` provides development, production, and testing settings. |
| **Containerisation** | Dockerfile & `docker-compose.yml` for easy deployment. |
| **CI/CD** | GitHub Actions workflow runs linting, tests, and builds Docker image on push. |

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

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the development server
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

---

## 🧪 Testing

```bash
# Run the full test suite with coverage
pytest tests/ -v --cov=app
```

All 29 tests pass (`9.5s`). The suite covers authentication, main pages, cart workflow, order processing, admin access, and utility validation.

---

## 📦 CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) automatically:
1. **Lints** code with **black**, **isort**, and **flake8**.
2. **Runs** the pytest suite with coverage reporting.
3. **Builds** a Docker image (on pushes to `main`).
4. **Provides** a placeholder deploy step (customise for your platform).

---

## 🔐 Security Improvements

- Passwords are stored using **Werkzeug's salted hash** (not plain SHA‑256).
- All SQL statements use **parameterised queries** to prevent injection.
- CSRF protection enabled via **Flask‑WTF**.
- Session cookies are signed with a secret key from the environment (`SECRET_KEY`).
- Optional **"Remember Me"** extends session lifetime to 30 days.

---

## 📂 Database Schema (Updated)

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
    image_url TEXT            -- optional image for UI
);

-- foods ----------------------------------------------------------
CREATE TABLE IF NOT EXISTS foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT,
    description TEXT,
    price REAL,
    image_url TEXT            -- optional image for UI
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
- The admin user is auto‑created on first run and has access to the `/admin` dashboard.

---

## 📦 Future Enhancements

- Migrate to a micro‑services architecture.
- Integrate a real payment gateway (Stripe, Razorpay, etc.).
- Add JWT‑based authentication for stateless APIs.
- Real‑time order updates via WebSockets.
- Deploy to cloud platforms (AWS ECS, GCP Cloud Run, Azure App Service).
- Expand test coverage and add performance benchmarks.

---

## 📄 License

This project is provided for educational purposes as part of the URK24CS1024 coursework.

---

*Online Food Ordering System – Modular Flask Architecture*  
*Built with Flask, SQLite, Docker, and Bootstrap*