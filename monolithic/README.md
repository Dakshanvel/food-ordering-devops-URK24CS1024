# Online Food Ordering System

A Flask-based food ordering application built as a **monolithic** project. Customers can browse restaurants, manage a cart, place orders, and track deliveries. Administrators can manage delivery status from a protected dashboard.

## Features

- Customer registration, login, and profile management
- Restaurant and menu browsing
- Session-based shopping cart
- Order placement, simulated payment, and order tracking
- Admin dashboard for delivery management
- SQLite database, CSRF protection, and hashed passwords

## Technology

| Area | Tools |
| --- | --- |
| Application | Python, Flask |
| Database | SQLite |
| Templates | Jinja2, HTML, Bootstrap |
| Security | Werkzeug password hashing, Flask-WTF |
| Testing tools | pytest, pytest-cov |

## Project structure

```text
monolithic/
├── diagrams/
│   └── monolithic_architecture.svg
├── documentations/
│   └── monolithic-architecture.md
└── monolithic architecture/
    ├── mono-app.py
    ├── templates/
    ├── tests/
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── .env.example
    ├── Dockerfile
    └── docker-compose.yml
```

The application is implemented in `mono-app.py`; templates and tests are kept in their respective folders.

## Run locally

From the repository root:

```bash
cd "monolithic/monolithic architecture"
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and start the application:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set a unique `SECRET_KEY` before using the app beyond local development.

```powershell
# Windows PowerShell
Copy-Item .env.example .env
python mono-app.py
```

```bash
# macOS / Linux
cp .env.example .env
python mono-app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). The SQLite database is created as `food_ordering.db` in the application directory.

## Demo administrator

The application creates a default administrator account on first run:

| Email | Password |
| --- | --- |
| `admin@food.com` | `admin123` |

This account is for local demonstration only. Change or remove the default credentials before deployment.

## Routes

| Method | Route | Description | Access |
| --- | --- | --- | --- |
| GET | `/` | Browse restaurants | Public |
| GET, POST | `/register` | Create an account | Public |
| GET, POST | `/login` | Sign in | Public |
| GET | `/logout` | Sign out | Signed in |
| GET, POST | `/profile` | View or update profile | Signed in |
| GET | `/restaurant/<id>` | Browse a restaurant menu | Public |
| POST | `/add/<food_id>` | Add an item to the cart | Signed in |
| GET, POST | `/cart` | View or update the cart | Signed in |
| GET, POST | `/checkout` | Place an order | Signed in |
| GET, POST | `/pay/<order_id>` | Process a simulated payment | Signed in |
| GET | `/orders` | View order history | Signed in |
| GET | `/track/<order_id>` | Track an order | Signed in |
| GET, POST | `/admin` | Manage deliveries | Administrator |

## Notes

- Payments are simulated; no real payment provider is connected.
- The Docker files currently reference `run.py` and `wsgi.py`, which are not included in this project layout; they need to be aligned before using Docker.
- See [`documentations/monolithic-architecture.md`](documentations/monolithic-architecture.md) for additional architecture details.
