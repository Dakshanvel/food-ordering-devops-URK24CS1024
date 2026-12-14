# Online Food Ordering System - Monolithic Architecture

A complete, production-ready monolithic Flask application for an online food ordering system with all essential features implemented in a single codebase.

## 🚀 Features

| Feature | Description |
|---------|-------------|
| **User Management** | Registration, login, logout, profile management with secure password hashing |
| **Restaurant Management** | Browse restaurants by cuisine, search functionality |
| **Menu Management** | View food items with descriptions and prices per restaurant |
| **Shopping Cart** | Add/remove items, update quantities, calculate totals |
| **Order Management** | Place orders, generate unique order IDs, order history |
| **Payment Management** | Multiple payment methods (UPI, Card, COD), transaction tracking |
| **Order Tracking** | Real-time order status with visual progress bar |
| **Delivery Management** | Admin dashboard for delivery partner assignment and status updates |

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CUSTOMER / BROWSER                            │
│                      (HTTP Requests/Responses)                       │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                           FRONTEND                                   │
│                  (HTML Templates, Bootstrap 5, CSS)                  │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    SINGLE FLASK APPLICATION                          │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐      │
│  │ User Mgmt    │ Restaurant   │ Menu Mgmt    │ Shopping Cart│      │
│  │ Register,    │ List, Search │ Food Items,  │ Add, Remove, │      │
│  │ Login,       │ Cuisine      │ Descriptions,│ Update Qty,  │      │
│  │ Profile      │ Filter       │ Prices       │ Calculate    │      │
│  ├──────────────┼──────────────┼──────────────┼──────────────┤      │
│  │ Order Mgmt   │ Payment Mgmt │ Order Track. │ Delivery Mgmt│      │
│  │ Place Orders,│ UPI, Card,   │ History,     │ Assign       │      │
│  │ Generate ID  │ COD, Status  │ Progress Bar │ Partner,     │      │
│  │              │              │              │ Update Status│      │
│  └──────────────┴──────────────┴──────────────┴──────────────┘      │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      SHARED DATABASE                                 │
│              (food_ordering.db - SQLite)                             │
│  ┌─────────┬────────────┬────────┬─────────┬──────────────┐        │
│  │ users   │ restaurants│ foods  │ orders  │ order_items  │        │
│  └─────────┴────────────┴────────┴─────────┴──────────────┘        │
└─────────────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
monolithic/
├── README.md                              # This file
├── monolithic architecture/
│   ├── mono-app.py                        # Main Flask application
│   ├── requirements.txt                   # Python dependencies
│   └── food_ordering.db                   # SQLite database (auto-generated)
├── diagrams/
│   └── monolithic_architecture.svg        # Architecture diagram
└── documentations/
    └── monolithic-architecture.md         # Detailed technical documentation
```

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | Flask 3.0.0 |
| Database | SQLite 3 |
| Frontend | HTML5, CSS3, Bootstrap 5.3.3 |
| Template Engine | Jinja2 (render_template_string) |
| Session Management | Flask Sessions |
| Password Hashing | SHA-256 (hashlib) |
| Unique ID Generation | UUID4 |

## 📋 Prerequisites

- Python 3.8+
- pip

## ⚡ Quick Start

### 1. Navigate to the application directory
```bash
cd "monolithic architecture"
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
python mono-app.py
```

### 4. Access the application
- Open your browser to: `http://localhost:5000`
- **Admin Login:** `admin@food.com` / `admin123`

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,      -- SHA-256 hashed
    address TEXT
);
```

### Restaurants Table
```sql
CREATE TABLE restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    cuisine TEXT
);
```

### Foods Table
```sql
CREATE TABLE foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT,
    description TEXT,
    price REAL
);
```

### Orders Table
```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id TEXT UNIQUE,        -- e.g., FOODA1B2C3D4
    user_id INTEGER,
    address TEXT,
    total REAL,
    status TEXT DEFAULT 'Received',
    payment_method TEXT,
    payment_status TEXT DEFAULT 'Pending',
    transaction_id TEXT,
    delivery_partner TEXT
);
```

### Order Items Table
```sql
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,            -- References orders.order_id
    food_name TEXT,
    quantity INTEGER,
    price REAL
);
```

## 📍 API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/` | Home - list restaurants | No |
| GET/POST | `/register` | User registration | No |
| GET/POST | `/login` | User login | No |
| GET | `/logout` | User logout | Yes |
| GET/POST | `/profile` | View/update profile | Yes |
| GET | `/restaurant/<id>` | View restaurant menu | No |
| POST | `/add/<food_id>` | Add to cart | Yes |
| GET/POST | `/cart` | View/update cart | Yes |
| GET/POST | `/checkout` | Place order | Yes |
| GET/POST | `/pay/<order_id>` | Process payment | Yes |
| GET | `/orders` | View order history | Yes |
| GET | `/track/<order_id>` | Track order status | Yes |
| GET/POST | `/admin` | Delivery management | Admin |

## 👤 Default Admin Account

- **Email:** admin@food.com
- **Password:** admin123

The admin account is created automatically on first run and has access to the Delivery Management Dashboard at `/admin`.

## 🔐 Security Features

- Passwords hashed using SHA-256 before storage
- Session-based authentication with secret key
- Admin routes protected by `is_admin` session flag
- SQL parameterization to prevent injection
- Input validation on quantities (1-100)

## 📦 Sample Data (Auto-seeded)

### Restaurants
1. **Spice Garden** - Indian
2. **Pizza Palace** - Italian
3. **Burger Hub** - Fast Food
4. **Food Corner** - Chinese

### Foods
- **Spice Garden:** Chicken Biryani (₹180), Paneer Butter Masala (₹150), Masala Dosa (₹80)
- **Pizza Palace:** Margherita Pizza (₹200), Farmhouse Pizza (₹250)
- **Burger Hub:** Veg Burger (₹100), Chicken Burger (₹150)
- **Food Corner:** Fried Rice (₹120), Noodles (₹130)

## ⚠️ Limitations (Academic Prototype)

- Single-file monolithic implementation
- Simulated payment processing (no real gateway)
- No real-time notifications (SMS/email)
- No refund/cancellation/coupon features
- Local SQLite database (not production-ready)
- In-memory session storage (not scalable)

## 🚀 Future Enhancements

- Migrate to microservices architecture
- Add real payment gateway integration (Razorpay, Stripe)
- Implement JWT-based authentication
- Add WebSocket for real-time order tracking
- Containerize with Docker
- Deploy to cloud (AWS/GCP/Azure)
- Add comprehensive test suite
- Implement CI/CD pipeline

## 📚 Documentation

For detailed technical documentation, see:
- [Architecture Documentation](documentations/monolithic-architecture.md)
- [Architecture Diagram](diagrams/monolithic_architecture.svg)

## 📄 License

This project is developed for educational purposes as part of the URK24CS1024 coursework.

---

*Online Food Ordering System - Monolithic Architecture*  
*Built with Flask, SQLite, and Bootstrap*