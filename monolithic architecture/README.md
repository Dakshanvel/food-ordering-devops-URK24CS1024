# Monolithic Architecture - Online Food Ordering System

A complete monolithic Flask application implementing all 8 features of an online food ordering system.

## Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | **User Management** | Register, login, logout, profile with delivery address |
| 2 | **Restaurant Management** | List & search restaurants by name/cuisine |
| 3 | **Menu Management** | Display food items with descriptions & prices |
| 4 | **Shopping Cart** | Add/remove items, update quantities, calculate totals |
| 5 | **Order Management** | Place orders, generate unique order IDs |
| 6 | **Payment Management** | Simulated UPI/Card/COD with transaction tracking |
| 7 | **Order Tracking** | Order history + status progress bar |
| 8 | **Delivery Management** | Admin dashboard to assign partners & update status |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python mono-app.py
```

Open browser at `http://localhost:5000`

## Default Admin Login
- **Email**: admin@food.com
- **Password**: admin123

## Project Structure

```
monolithic architecture/
├── mono-app.py          # Main Flask application (730 lines)
├── requirements.txt     # Flask 3.0.0
├── food_ordering.db     # SQLite database (auto-created)
└── README.md           # This file
```

## Technology Stack

- **Backend**: Flask 3.0.0
- **Database**: SQLite 3
- **Frontend**: HTML5, CSS3, Bootstrap 5.3.3
- **Auth**: Session-based with SHA-256 password hashing
- **Templates**: Jinja2 (render_template_string)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Home - list restaurants |
| GET/POST | `/register` | User registration |
| GET/POST | `/login` | User login |
| GET | `/logout` | User logout |
| GET/POST | `/profile` | View/update profile |
| GET | `/restaurant/<id>` | View restaurant menu |
| POST | `/add/<food_id>` | Add to cart |
| GET/POST | `/cart` | View/update cart |
| GET/POST | `/checkout` | Place order |
| GET/POST | `/pay/<order_id>` | Process payment |
| GET | `/orders` | View order history |
| GET | `/track/<order_id>` | Track order status |
| GET/POST | `/admin` | Delivery management (admin) |

## Database Schema

- **users** - id, name, email, password (hashed), address
- **restaurants** - id, name, cuisine
- **foods** - id, restaurant_id, name, description, price
- **orders** - id, order_id, user_id, address, total, status, payment_method, payment_status, transaction_id, delivery_partner
- **order_items** - id, order_id, food_name, quantity, price

## Sample Data

4 restaurants (Indian, Italian, Fast Food, Chinese) with 9 food items.

## Documentation

- [Architecture Diagram](../diagrams/monolithic_architecture.svg)
- [Full Documentation](../documentations/monolithic-architecture.md)

## Limitations (Academic Prototype)

- Single-file monolithic implementation
- Simulated payment processing
- No real-time notifications
- Local SQLite database
- In-memory session storage