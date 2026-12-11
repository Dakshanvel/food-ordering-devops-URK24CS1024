# Food Ordering DevOps – URK24CS1024

A Python Flask prototype that demonstrates a food ordering workflow using both monolithic and microservices-style application designs.

Customers can register, browse restaurants and menus, manage a cart, place an order, select a payment method, and track delivery. An administrator can assign delivery partners and update order status.

## Architecture

The repository contains two implementations:

| Implementation | Location | Data storage |
|---|---|---|
| Monolithic | `monolithic architecture/mono-app.py` | One shared `food_ordering.db` database |
| Microservices-style | `microservices architecture/micro-app.py` | Separate SQLite databases for users, restaurants, orders, payments, and delivery |

The microservices implementation is an academic simulation. It separates responsibilities and database files, but every route runs in a single Flask process and is not independently deployable.

## Features

- Customer registration and login
- User profile and delivery address management
- Restaurant and cuisine search
- Restaurant menus with descriptions and prices
- Shopping cart quantity management
- Unique order IDs and delivery-address collection
- Payment-method and transaction-status recording
- Order progress: `Received`, `Preparing`, `Picked Up`, and `Delivered`
- Administrator delivery-partner assignment
- Delivery-status updates

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | Flask |
| Frontend | HTML, CSS, Bootstrap |
| Database | SQLite |
| Authentication | Flask sessions and SHA-256 password hashing |
| Architecture | Monolithic and microservices-style |

## Project Structure

```text
food-ordering-devops-URK24CS1024/
├── monolithic architecture/
│   ├── mono-app.py
│   └── food_ordering.db
├── microservices architecture/
│   ├── micro-app.py
│   ├── users.db
│   ├── restaurants.db
│   ├── orders.db
│   ├── payments.db
│   └── delivery.db
├── documentations/
│   ├── problem-statement.md
│   ├── architecture-comparison.md
│   └── api-gateway-and-practices.md
└── diagrams/
    ├── app work flow.png
    ├── devops work flow.png
    └── monolithic architecture.png
```

SQLite databases are created or initialized when the selected application starts.

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Dakshanvel/food-ordering-devops-URK24CS1024.git
cd food-ordering-devops-URK24CS1024
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Flask

```bash
pip install flask
```

## Run the Monolithic Application

```bash
cd "monolithic architecture"
python mono-app.py
```

Open `http://127.0.0.1:5000`.

## Run the Microservices-Style Application

```bash
cd "microservices architecture"
python micro-app.py
```

Open `http://127.0.0.1:5000`.

The microservices application also provides a health endpoint at:

```text
http://127.0.0.1:5000/api/health
```

## Admin Access

Both implementations create a demonstration administrator:

- **Email:** `admin@food.com`
- **Password:** `admin123`

Use the administrator account to open the delivery management dashboard.

## Routes

The applications expose browser routes for registration, login, profile editing, restaurant browsing, cart management, checkout, payment, order history, delivery tracking, and administration. The monolithic and microservices-style implementations use slightly different route paths for some operations.

## Documentation

| Document | Description |
|---|---|
| [`documentations/problem-statement.md`](documentations/problem-statement.md) | Requirements, scope, and functional objectives |
| [`documentations/architecture-comparison.md`](documentations/architecture-comparison.md) | Comparison of monolithic and microservices architectures |
| [`documentations/api-gateway-and-practices.md`](documentations/api-gateway-and-practices.md) | Proposed API contracts and microservices practices |

## Future Enhancements

- Run each microservice as an independent deployable process
- Add an API gateway and inter-service authentication
- Integrate Docker and container orchestration
- Add CI/CD automation
- Replace SQLite with service-owned databases
- Integrate a real payment provider
- Add real-time tracking and notification services
- Add centralized logging and monitoring

## Author

**Registration Number:** URK24CS1024

## License

This project is for educational and academic use.