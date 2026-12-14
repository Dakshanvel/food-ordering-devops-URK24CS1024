"""Database models and initialization"""
import sqlite3
import os
from werkzeug.security import generate_password_hash


def get_db_connection(db_path):
    """Get a database connection"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path):
    """Initialize database schema"""
    db = get_db_connection(db_path)

    db.executescript(
        """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        address TEXT,
        is_admin BOOLEAN DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        cuisine TEXT,
        image_url TEXT
    );

    CREATE TABLE IF NOT EXISTS foods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER,
        name TEXT,
        description TEXT,
        price REAL,
        image_url TEXT
    );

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

    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT,
        food_name TEXT,
        quantity INTEGER,
        price REAL
    );
    """
    )

    # Add is_admin column if it doesn't exist (for existing databases)
    try:
        db.execute("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0")
    except sqlite3.OperationalError:
        pass

    # Add created_at column to orders if it doesn't exist
    try:
        db.execute(
            "ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
        )
    except sqlite3.OperationalError:
        pass

    # Add image_url columns if they don't exist
    try:
        db.execute("ALTER TABLE restaurants ADD COLUMN image_url TEXT")
    except sqlite3.OperationalError:
        pass

    try:
        db.execute("ALTER TABLE foods ADD COLUMN image_url TEXT")
    except sqlite3.OperationalError:
        pass

    if db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
        restaurants = [
            (
                "Spice Garden",
                "Indian",
                "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=400",
            ),
            (
                "Pizza Palace",
                "Italian",
                "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=400",
            ),
            (
                "Burger Hub",
                "Fast Food",
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400",
            ),
            (
                "Food Corner",
                "Chinese",
                "https://images.unsplash.com/photo-1526318896980-cf78c088247c?w=400",
            ),
        ]

        db.executemany(
            "INSERT INTO restaurants(name,cuisine,image_url) VALUES (?,?,?)",
            restaurants,
        )

        foods = [
            (
                1,
                "Chicken Biryani",
                "Delicious chicken biryani",
                180,
                "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=300",
            ),
            (
                1,
                "Paneer Butter Masala",
                "Creamy paneer curry",
                150,
                "https://images.unsplash.com/photo-1631452180539-96aca7d4833d?w=300",
            ),
            (
                1,
                "Masala Dosa",
                "South Indian crispy dosa",
                80,
                "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=300",
            ),
            (
                2,
                "Margherita Pizza",
                "Classic cheese pizza",
                200,
                "https://images.unsplash.com/photo-1574071318508-1cdbab80d0c2?w=300",
            ),
            (
                2,
                "Farmhouse Pizza",
                "Vegetable loaded pizza",
                250,
                "https://images.unsplash.com/photo-1565299585323-38174c4a6471?w=300",
            ),
            (
                3,
                "Veg Burger",
                "Fresh vegetable burger",
                100,
                "https://images.unsplash.com/photo-1520072959219-c595dc870360?w=300",
            ),
            (
                3,
                "Chicken Burger",
                "Crispy chicken burger",
                150,
                "https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=300",
            ),
            (
                4,
                "Fried Rice",
                "Chinese vegetable fried rice",
                120,
                "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=300",
            ),
            (
                4,
                "Noodles",
                "Spicy Chinese noodles",
                130,
                "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=300",
            ),
        ]

        db.executemany(
            """INSERT INTO foods
            (restaurant_id,name,description,price,image_url)
            VALUES (?,?,?,?,?)""",
            foods,
        )

    # Update image_url for existing restaurants if they are NULL
    restaurant_images = {
        1: "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=400",
        2: "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=400",
        3: "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400",
        4: "https://images.unsplash.com/photo-1526318896980-cf78c088247c?w=400",
    }
    for rid, img_url in restaurant_images.items():
        db.execute(
            "UPDATE restaurants SET image_url = ? WHERE id = ? AND (image_url IS NULL OR image_url = '')",
            (img_url, rid)
        )

    # Update image_url for existing foods if they are NULL
    food_images = {
        1: "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=300",
        2: "https://images.unsplash.com/photo-1631452180539-96aca7d4833d?w=300",
        3: "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=300",
        4: "https://images.unsplash.com/photo-1574071318508-1cdbab80d0c2?w=300",
        5: "https://images.unsplash.com/photo-1565299585323-38174c4a6471?w=300",
        6: "https://images.unsplash.com/photo-1520072959219-c595dc870360?w=300",
        7: "https://images.unsplash.com/photo-1606755962773-d324e0a13086?w=300",
        8: "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=300",
        9: "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=300",
    }
    for fid, img_url in food_images.items():
        db.execute(
            "UPDATE foods SET image_url = ? WHERE id = ? AND (image_url IS NULL OR image_url = '')",
            (img_url, fid)
        )

    # Demo administrator
    admin = db.execute(
        "SELECT id FROM users WHERE email=?", ("admin@food.com",)
    ).fetchone()

    if not admin:
        db.execute(
            "INSERT INTO users(name,email,password,address,is_admin) VALUES(?,?,?,?,?)",
            (
                "Admin",
                "admin@food.com",
                generate_password_hash("admin123"),
                "Admin Office",
                1,
            ),
        )

    db.commit()
    db.close()


# Model classes for easier data handling
class User:
    def __init__(self, id, name, email, password, address, is_admin):
        self.id = id
        self.name = name
        self.email = email
        self.password = password
        self.address = address
        self.is_admin = bool(is_admin)

    @staticmethod
    def from_row(row):
        if row:
            return User(
                row["id"],
                row["name"],
                row["email"],
                row["password"],
                row["address"],
                row["is_admin"],
            )
        return None


class Restaurant:
    def __init__(self, id, name, cuisine, image_url):
        self.id = id
        self.name = name
        self.cuisine = cuisine
        self.image_url = image_url

    @staticmethod
    def from_row(row):
        if row:
            return Restaurant(row["id"], row["name"], row["cuisine"], row["image_url"])
        return None


class Food:
    def __init__(self, id, restaurant_id, name, description, price, image_url):
        self.id = id
        self.restaurant_id = restaurant_id
        self.name = name
        self.description = description
        self.price = price
        self.image_url = image_url

    @staticmethod
    def from_row(row):
        if row:
            return Food(
                row["id"],
                row["restaurant_id"],
                row["name"],
                row["description"],
                row["price"],
                row["image_url"],
            )
        return None


class Order:
    def __init__(
        self,
        id,
        order_id,
        user_id,
        address,
        total,
        status,
        payment_method,
        payment_status,
        transaction_id,
        delivery_partner,
        created_at,
    ):
        self.id = id
        self.order_id = order_id
        self.user_id = user_id
        self.address = address
        self.total = total
        self.status = status
        self.payment_method = payment_method
        self.payment_status = payment_status
        self.transaction_id = transaction_id
        self.delivery_partner = delivery_partner
        self.created_at = created_at

    @staticmethod
    def from_row(row):
        if row:
            return Order(
                row["id"],
                row["order_id"],
                row["user_id"],
                row["address"],
                row["total"],
                row["status"],
                row["payment_method"],
                row["payment_status"],
                row["transaction_id"],
                row["delivery_partner"],
                row["created_at"],
            )
        return None


class OrderItem:
    def __init__(self, id, order_id, food_name, quantity, price):
        self.id = id
        self.order_id = order_id
        self.food_name = food_name
        self.quantity = quantity
        self.price = price

    @staticmethod
    def from_row(row):
        if row:
            return OrderItem(
                row["id"],
                row["order_id"],
                row["food_name"],
                row["quantity"],
                row["price"],
            )
        return None
