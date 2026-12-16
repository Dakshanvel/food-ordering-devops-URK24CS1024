from flask import Flask, request, redirect, url_for, session, render_template, flash, g
import sqlite3
import uuid
import os
import re
from functools import wraps
from datetime import timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
app.config["WTF_CSRF_ENABLED"] = True
app.config["TEMPLATES_AUTO_RELOAD"] = True
# Session config for "Remember Me" - 30 days if checked, browser session if not
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

# Initialize CSRF protection
csrf = CSRFProtect(app)

DB = "food_ordering.db"


# ---------------- DATABASE ----------------


def get_db():
    """Get database connection from Flask's g object (per-request)"""
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    """Close database connection at end of request"""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Initialize database schema"""
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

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
        pass  # Column already exists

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


# ---------------- VALIDATION HELPERS ----------------


def validate_name(name: str) -> tuple[bool, str]:
    """Validate name field"""
    if not name or not name.strip():
        return False, "Name is required"
    if len(name.strip()) > 100:
        return False, "Name must be 100 characters or less"
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    """Validate email field"""
    if not email or not email.strip():
        return False, "Email is required"
    if len(email) > 255:
        return False, "Email must be 255 characters or less"
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password field"""
    if not password:
        return False, "Password is required"
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if len(password) > 128:
        return False, "Password must be 128 characters or less"
    return True, ""


def validate_address(address: str) -> tuple[bool, str]:
    """Validate address field"""
    if address and len(address) > 500:
        return False, "Address must be 500 characters or less"
    return True, ""


def validate_quantity(qty: str) -> tuple[bool, str, int]:
    """Validate quantity field"""
    try:
        qty_int = int(qty)
        if qty_int < 0:
            return False, "Quantity cannot be negative", 0
        if qty_int > 100:
            return False, "Quantity cannot exceed 100", 0
        return True, "", qty_int
    except (ValueError, TypeError):
        return False, "Invalid quantity", 0


# ---------------- HELPERS ----------------


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)

    return wrapper


# ---------------- HOME / RESTAURANTS ----------------


@app.route("/")
def home():
    db = get_db()
    search = request.args.get("search", "").strip()

    if search:
        # Case-insensitive search using LOWER()
        search_lower = f"%{search.lower()}%"
        restaurants = db.execute(
            "SELECT * FROM restaurants WHERE LOWER(name) LIKE ? OR LOWER(cuisine) LIKE ?",
            (search_lower, search_lower),
        ).fetchall()
    else:
        restaurants = db.execute("SELECT * FROM restaurants").fetchall()

    return render_template("home.html", restaurants=restaurants, search=search)


# ---------------- REGISTRATION ----------------


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Validation
        valid, msg = validate_name(name)
        if not valid:
            flash(msg, "error")
            return render_template("register.html")

        valid, msg = validate_email(email)
        if not valid:
            flash(msg, "error")
            return render_template("register.html")

        valid, msg = validate_password(password)
        if not valid:
            flash(msg, "error")
            return render_template("register.html")

        password_hash = generate_password_hash(password)

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password_hash),
            )
            db.commit()
            flash("Registration successful. Please login.", "success")
            return redirect("/login")
        except sqlite3.IntegrityError:
            flash("Email already registered.", "error")

    return render_template("register.html")


# ---------------- LOGIN ----------------


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html")

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["is_admin"] = bool(user["is_admin"])

            # Set session to permanent if "Remember Me" is checked
            session.permanent = remember

            flash("Login successful!", "success")
            return redirect("/")

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    # Clear cart on logout
    session.pop("cart", None)
    session.clear()
    flash("You have been logged out.", "info")
    return redirect("/")


# ---------------- PROFILE ----------------


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()

    if request.method == "POST":
        # Check if delete account requested
        if request.form.get("delete_account") == "confirm":
            user_id = session["user_id"]

            # Delete user's orders and order items (cascade)
            orders = db.execute(
                "SELECT order_id FROM orders WHERE user_id=?", (user_id,)
            ).fetchall()
            for order in orders:
                db.execute(
                    "DELETE FROM order_items WHERE order_id=?", (order["order_id"],)
                )
            db.execute("DELETE FROM orders WHERE user_id=?", (user_id,))

            # Delete user
            db.execute("DELETE FROM users WHERE id=?", (user_id,))
            db.commit()

            session.clear()
            flash("Your account has been deleted.", "success")
            return redirect("/")

        # Regular profile update
        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()

        valid, msg = validate_name(name)
        if not valid:
            flash(msg, "error")
            return redirect("/profile")

        valid, msg = validate_address(address)
        if not valid:
            flash(msg, "error")
            return redirect("/profile")

        db.execute(
            "UPDATE users SET name=?, address=? WHERE id=?",
            (name, address, session["user_id"]),
        )
        db.commit()
        session["name"] = name
        flash("Profile updated.", "success")

    user = db.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()

    return render_template("profile.html", user=user)


# ---------------- FOOD MENU ----------------


@app.route("/restaurant/<int:rid>")
def restaurant(rid):
    db = get_db()
    restaurant = db.execute("SELECT * FROM restaurants WHERE id=?", (rid,)).fetchone()

    foods = db.execute("SELECT * FROM foods WHERE restaurant_id=?", (rid,)).fetchall()

    if not restaurant:
        return "Restaurant not found", 404

    return render_template("restaurant.html", restaurant=restaurant, foods=foods)


# ---------------- SHOPPING CART ----------------


@app.route("/add/<int:fid>", methods=["POST"])
@login_required
def add_cart(fid):
    db = get_db()
    food = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()

    if not food:
        return "Food not found", 404

    valid, msg, quantity = validate_quantity(request.form.get("quantity", "1"))
    if not valid:
        flash(msg, "error")
        return redirect(f"/restaurant/{food['restaurant_id']}")

    cart = session.get("cart", {})
    key = str(fid)

    cart[key] = cart.get(key, 0) + quantity
    session["cart"] = cart
    flash("Food added to cart.", "success")
    return redirect("/cart")


@app.route("/cart", methods=["GET", "POST"])
@login_required
def cart():
    if request.method == "POST":
        cart_data = session.get("cart", {})
        for fid in list(cart_data):
            value = request.form.get("qty_" + fid)
            if value is not None:
                valid, msg, qty = validate_quantity(value)
                if valid:
                    cart_data[fid] = qty
                    if cart_data[fid] == 0:
                        del cart_data[fid]
                else:
                    flash(f"Invalid quantity for item {fid}: {msg}", "error")
        session["cart"] = cart_data

    db = get_db()
    items = []
    total = 0

    for fid, qty in session.get("cart", {}).items():
        food = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()

        if food:
            subtotal = food["price"] * qty
            total += subtotal
            items.append(
                {
                    "id": fid,
                    "name": food["name"],
                    "price": food["price"],
                    "qty": qty,
                    "subtotal": subtotal,
                    "image_url": food["image_url"],
                }
            )

    return render_template("cart.html", items=items, total=total)


# ---------------- ORDER PLACEMENT ----------------


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_data = session.get("cart", {})

    if not cart_data:
        flash("Your cart is empty.", "error")
        return redirect("/cart")

    db = get_db()
    total = 0
    order_items = []

    for fid, qty in cart_data.items():
        food = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()
        if food:
            subtotal = food["price"] * qty
            total += subtotal
            order_items.append(
                {
                    "name": food["name"],
                    "quantity": qty,
                    "price": food["price"],
                    "subtotal": subtotal,
                }
            )

    user = db.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        method = request.form.get("payment", "")

        valid, msg = validate_address(address)
        if not valid:
            flash(msg, "error")
            return render_template("checkout.html", total=total, user=user)

        if method not in ("UPI", "Card", "COD"):
            flash("Invalid payment method.", "error")
            return render_template("checkout.html", total=total, user=user)

        order_id = "FOOD" + uuid.uuid4().hex[:8].upper()

        db.execute(
            """
        INSERT INTO orders
        (order_id,user_id,address,total,payment_method)
        VALUES(?,?,?,?,?)
        """,
            (order_id, session["user_id"], address, total, method),
        )

        for item in order_items:
            db.execute(
                """
            INSERT INTO order_items
            (order_id,food_name,quantity,price)
            VALUES(?,?,?,?)
            """,
                (order_id, item["name"], item["quantity"], item["price"]),
            )

        db.commit()
        session.pop("cart", None)

        # Order confirmation flash with summary
        items_summary = ", ".join(
            [f"{item['name']} × {item['quantity']}" for item in order_items]
        )
        flash(
            f"Order {order_id} placed successfully! Items: {items_summary}. Total: ₹{total:.2f}",
            "success",
        )

        return redirect("/pay/" + order_id)

    return render_template(
        "checkout.html", total=total, user=user, order_items=order_items
    )


# ---------------- ONLINE PAYMENT ----------------


@app.route("/pay/<order_id>", methods=["GET", "POST"])
@login_required
def pay(order_id):
    db = get_db()
    order = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"]),
    ).fetchone()

    if not order:
        return "Order not found", 404

    if request.method == "POST":
        # Demo payment simulation only.
        # Real payments require a payment gateway integration.
        if order["payment_method"] == "COD":
            status = "Pending"
            transaction = None
        else:
            status = "Successful"
            transaction = "TXN" + uuid.uuid4().hex[:10].upper()

        db.execute(
            """
        UPDATE orders SET payment_status=?, transaction_id=?
        WHERE order_id=?
        """,
            (status, transaction, order_id),
        )

        db.commit()
        return redirect("/track/" + order_id)

    return render_template("pay.html", order=order)


# ---------------- MY ORDERS ----------------


@app.route("/orders")
@login_required
def orders():
    db = get_db()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (session["user_id"],)
    ).fetchall()

    return render_template("orders.html", orders=orders)


# ---------------- ORDER TRACKING ----------------


@app.route("/track/<order_id>")
@login_required
def track(order_id):
    db = get_db()
    order = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"]),
    ).fetchone()

    items = (
        db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
        if order
        else []
    )

    if not order:
        return "Order not found", 404

    return render_template("track.html", order=order, items=items)


# ---------------- DELIVERY MANAGEMENT ----------------


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    if not session.get("is_admin"):
        return "Access Denied: Admin only", 403

    db = get_db()

    # Pagination
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    if request.method == "POST":
        order_id = request.form.get("order_id", "").strip()
        status = request.form.get("status", "").strip()
        partner = request.form.get("partner", "").strip()

        valid_statuses = ["Received", "Preparing", "Picked Up", "Delivered"]
        if status not in valid_statuses:
            flash("Invalid status.", "error")
        elif len(partner) > 100:
            flash("Partner name must be 100 characters or less.", "error")
        else:
            db.execute(
                """
            UPDATE orders
            SET status=?, delivery_partner=?
            WHERE order_id=?
            """,
                (status, partner, order_id),
            )
            db.commit()
            flash("Delivery details updated.", "success")

    # Get total count for pagination
    total_orders = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_pages = (total_orders + per_page - 1) // per_page

    orders = db.execute(
        "SELECT * FROM orders ORDER BY id DESC LIMIT ? OFFSET ?", (per_page, offset)
    ).fetchall()

    return render_template(
        "admin.html", orders=orders, page=page, total_pages=total_pages
    )


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", debug=debug_mode)
