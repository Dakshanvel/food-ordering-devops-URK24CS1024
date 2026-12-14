# Monolithic Architecture Documentation
## Online Food Ordering System

---

## 1. Overview

This document describes the monolithic architecture for the Online Food Ordering System. The application implements all eight features within a single Flask application backed by a shared SQLite database.

---

## 2. Architecture Components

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

---

## 3. Eight Application Features

### 3.1 User Management
- **Routes**: `/register`, `/login`, `/logout`, `/profile`
- **Functionality**: Customer registration with name, email, password; secure password hashing (SHA-256); session-based authentication; profile management with delivery address

### 3.2 Restaurant Management
- **Route**: `/` (home page)
- **Functionality**: Display all restaurants with cuisine types; search by restaurant name or cuisine; responsive grid layout

### 3.3 Menu Management
- **Route**: `/restaurant/<int:rid>`
- **Functionality**: Display food items for selected restaurant; show name, description, price; add to cart functionality

### 3.4 Shopping Cart
- **Routes**: `/add/<int:fid>`, `/cart`
- **Functionality**: Add items with quantity; update quantities (0-100); remove items; calculate subtotals and grand total; session-based cart storage

### 3.5 Order Management
- **Route**: `/checkout`
- **Functionality**: Review cart; enter delivery address; select payment method; generate unique order ID (FOOD + 8-char hex); create order with items; clear cart after order

### 3.6 Payment Management
- **Route**: `/pay/<order_id>`
- **Functionality**: Simulated payment processing; support for UPI, Credit/Debit Card, Cash on Delivery; generate transaction IDs for online payments; update payment status (Pending/Successful)

### 3.7 Order Tracking
- **Routes**: `/orders`, `/track/<order_id>`
- **Functionality**: View order history; track individual order status (Received → Preparing → Picked Up → Delivered); display order items, payment status, transaction ID, delivery partner; visual progress bar

### 3.8 Delivery Management
- **Route**: `/admin` (admin only)
- **Functionality**: Admin dashboard to view all orders; assign delivery partners; update delivery status; protected by admin authentication

---

## 4. Database Schema

### 4.1 Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,      -- SHA-256 hashed
    address TEXT
);
```

### 4.2 Restaurants Table
```sql
CREATE TABLE restaurants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    cuisine TEXT
);
```

### 4.3 Foods Table
```sql
CREATE TABLE foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT,
    description TEXT,
    price REAL
);
```

### 4.4 Orders Table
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

### 4.5 Order Items Table
```sql
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,            -- References orders.order_id
    food_name TEXT,
    quantity INTEGER,
    price REAL
);
```

---

## 5. Sample Data

### Restaurants
1. Spice Garden - Indian
2. Pizza Palace - Italian
3. Burger Hub - Fast Food
4. Food Corner - Chinese

### Foods
- Spice Garden: Chicken Biryani (₹180), Paneer Butter Masala (₹150), Masala Dosa (₹80)
- Pizza Palace: Margherita Pizza (₹200), Farmhouse Pizza (₹250)
- Burger Hub: Veg Burger (₹100), Chicken Burger (₹150)
- Food Corner: Fried Rice (₹120), Noodles (₹130)

### Default Admin
- Email: admin@food.com
- Password: admin123

---

## 6. Technology Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | Flask 3.0.0 |
| Database | SQLite 3 |
| Frontend | HTML5, CSS3, Bootstrap 5.3.3 |
| Template Engine | Jinja2 (render_template_string) |
| Session Management | Flask Sessions |
| Password Hashing | SHA-256 (hashlib) |
| Unique ID Generation | UUID4 |

---

## 7. Setup & Run Instructions

### Prerequisites
- Python 3.8+
- pip

### Installation
```bash
cd "monolithic architecture"
pip install -r requirements.txt
```

### Run Application
```bash
python mono-app.py
```

### Access
- Open browser to: `http://localhost:5000`
- Admin login: `admin@food.com` / `admin123`

---

## 8. API Endpoints Summary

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

---

## 9. Security Considerations

- Passwords hashed using SHA-256 before storage
- Session-based authentication with secret key
- Admin routes protected by `is_admin` session flag
- SQL parameterization to prevent injection
- Input validation on quantities (1-100)

---

## 10. Limitations (Academic Prototype)

- Single-file monolithic implementation
- Simulated payment processing (no real gateway)
- No real-time notifications (SMS/email)
- No refund/cancellation/coupon features
- Local SQLite database (not production-ready)
- In-memory session storage (not scalable)

---

## 11. Future Enhancements

- Migrate to microservices architecture
- Add real payment gateway integration (Razorpay, Stripe)
- Implement JWT-based authentication
- Add WebSocket for real-time order tracking
- Containerize with Docker
- Deploy to cloud (AWS/GCP/Azure)
- Add comprehensive test suite
- Implement CI/CD pipeline

---

*Documentation generated for the Online Food Ordering System - Monolithic Architecture*