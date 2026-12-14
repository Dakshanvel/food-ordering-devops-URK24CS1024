from flask import Flask, request, redirect, url_for, session, render_template_string, flash, g
import sqlite3
import uuid
import os
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
app.config["WTF_CSRF_ENABLED"] = True

# Initialize CSRF protection
csrf = CSRFProtect(app)

DB = "food_ordering.db"


# ---------------- DATABASE ----------------

def connect():
    """Get database connection with context manager support"""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    db = connect()

    db.executescript("""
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
        cuisine TEXT
    );

    CREATE TABLE IF NOT EXISTS foods (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER,
        name TEXT,
        description TEXT,
        price REAL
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
    """)

    # Add is_admin column if it doesn't exist (for existing databases)
    try:
        db.execute("ALTER TABLE users ADD COLUMN is_admin BOOLEAN DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Add created_at column to orders if it doesn't exist
    try:
        db.execute("ALTER TABLE orders ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    except sqlite3.OperationalError:
        pass

    # Fix order_items.order_id type if needed (for existing databases)
    # Note: SQLite doesn't support ALTER COLUMN TYPE directly, so we skip this for existing DBs

    if db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
        restaurants = [
            ("Spice Garden", "Indian"),
            ("Pizza Palace", "Italian"),
            ("Burger Hub", "Fast Food"),
            ("Food Corner", "Chinese")
        ]

        db.executemany(
            "INSERT INTO restaurants(name,cuisine) VALUES (?,?)",
            restaurants
        )

        foods = [
            (1, "Chicken Biryani", "Delicious chicken biryani", 180),
            (1, "Paneer Butter Masala", "Creamy paneer curry", 150),
            (1, "Masala Dosa", "South Indian crispy dosa", 80),
            (2, "Margherita Pizza", "Classic cheese pizza", 200),
            (2, "Farmhouse Pizza", "Vegetable loaded pizza", 250),
            (3, "Veg Burger", "Fresh vegetable burger", 100),
            (3, "Chicken Burger", "Crispy chicken burger", 150),
            (4, "Fried Rice", "Chinese vegetable fried rice", 120),
            (4, "Noodles", "Spicy Chinese noodles", 130)
        ]

        db.executemany(
            """INSERT INTO foods
            (restaurant_id,name,description,price)
            VALUES (?,?,?,?)""",
            foods
        )

    # Demo administrator
    admin = db.execute(
        "SELECT id FROM users WHERE email=?",
        ("admin@food.com",)
    ).fetchone()

    if not admin:
        db.execute(
            "INSERT INTO users(name,email,password,address,is_admin) VALUES(?,?,?,?,?)",
            ("Admin", "admin@food.com",
             generate_password_hash("admin123"), "Admin Office", 1)
        )

    db.commit()
    db.close()


# ---------------- HELPERS ----------------

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


def page(content, **context):
    template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Food Ordering System</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
        rel="stylesheet">
        <style>
            body {background:#f5f5f5;}
            .navbar {background:#e74c3c;}
            .navbar a {color:white !important;}
            .card {margin-bottom:15px;}
            .container {margin-top:25px;}
        </style>
    </head>
    <body>
    <nav class="navbar navbar-expand-lg navbar-dark">
      <div class="container-fluid">
        <a class="navbar-brand" href="/">FoodExpress</a>
        <div class="navbar-nav">
          <a class="nav-link" href="/">Restaurants</a>
          <a class="nav-link" href="/cart">Cart</a>
          <a class="nav-link" href="/orders">My Orders</a>
          <a class="nav-link" href="/profile">Profile</a>
          <a class="nav-link" href="/admin">Delivery Admin</a>
          {% if session.get('user_id') %}
          <a class="nav-link" href="/logout">Logout</a>
          {% else %}
          <a class="nav-link" href="/login">Login</a>
          <a class="nav-link" href="/register">Register</a>
          {% endif %}
        </div>
      </div>
    </nav>
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% for category, message in messages %}
            <div class="alert alert-{{ 'success' if category == 'success' else 'danger' if category == 'error' else 'info' if category == 'info' else 'warning' }} alert-dismissible fade show">
              {{message}}
              <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
          {% endfor %}
        {% endwith %}
        """ + content + """
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    """
    return render_template_string(template, **context)


# ---------------- HOME / RESTAURANTS ----------------

@app.route("/")
def home():
    db = connect()
    search = request.args.get("search", "")

    restaurants = db.execute(
        "SELECT * FROM restaurants WHERE name LIKE ? OR cuisine LIKE ?",
        (f"%{search}%", f"%{search}%")
    ).fetchall()

    db.close()

    return page("""
    <h2>Find Your Favourite Food</h2>

    <form class="d-flex mb-4">
        <input class="form-control" name="search"
        placeholder="Search restaurants or cuisine">
        <button class="btn btn-danger">Search</button>
    </form>

    <div class="row">
    {% for r in restaurants %}
      <div class="col-md-4">
        <div class="card p-3">
          <h4>{{r.name}}</h4>
          <p>{{r.cuisine}}</p>
          <a class="btn btn-danger"
          href="/restaurant/{{r.id}}">View Menu</a>
        </div>
      </div>
    {% endfor %}
    </div>
    """, restaurants=restaurants)


# ---------------- REGISTRATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        db = connect()
        try:
            db.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password)
            )
            db.commit()
            flash("Registration successful. Please login.", "success")
            return redirect("/login")
        except sqlite3.IntegrityError:
            flash("Email already registered.", "error")
        finally:
            db.close()

    return page("""
    <h2>Registration</h2>
    <form method="POST">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <input class="form-control mb-2" name="name"
      placeholder="Full Name" required>
      <input class="form-control mb-2" type="email"
      name="email" placeholder="Email" required>
      <input class="form-control mb-2" type="password"
      name="password" placeholder="Password" required>
      <button class="btn btn-danger">Register</button>
    </form>
    """)


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = connect()
        user = db.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["is_admin"] = bool(user["is_admin"])
            flash("Login successful!", "success")
            return redirect("/")
        flash("Invalid email or password.", "error")

    return page("""
    <h2>Login</h2>
    <form method="POST">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <input class="form-control mb-2" name="email"
      type="email" placeholder="Email" required>
      <input class="form-control mb-2" name="password"
      type="password" placeholder="Password" required>
      <button class="btn btn-danger">Login</button>
    </form>
    <p class="mt-3">Admin: admin@food.com / admin123</p>
    """)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect("/")


# ---------------- PROFILE ----------------

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = connect()

    if request.method == "POST":
        db.execute(
            "UPDATE users SET name=?, address=? WHERE id=?",
            (request.form["name"], request.form["address"],
             session["user_id"])
        )
        db.commit()
        session["name"] = request.form["name"]
        flash("Profile updated.")

    user = db.execute(
        "SELECT * FROM users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    db.close()

    return page("""
    <h2>My Profile</h2>
    <form method="POST">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <label>Name</label>
      <input class="form-control mb-2" name="name"
      value="{{user.name}}" required>
      <label>Email</label>
      <input class="form-control mb-2" value="{{user.email}}" disabled>
      <label>Delivery Address</label>
      <textarea class="form-control mb-2"
      name="address">{{user.address or ''}}</textarea>
      <button class="btn btn-danger">Update Profile</button>
    </form>
    """, user=user)


# ---------------- FOOD MENU ----------------

@app.route("/restaurant/<int:rid>")
def restaurant(rid):
    db = connect()
    restaurant = db.execute(
        "SELECT * FROM restaurants WHERE id=?", (rid,)
    ).fetchone()

    foods = db.execute(
        "SELECT * FROM foods WHERE restaurant_id=?", (rid,)
    ).fetchall()
    db.close()

    if not restaurant:
        return "Restaurant not found", 404

    return page("""
    <h2>{{restaurant.name}} - Menu</h2>
    <div class="row">
    {% for f in foods %}
      <div class="col-md-4">
        <div class="card p-3">
          <h5>{{f.name}}</h5>
          <p>{{f.description}}</p>
          <h5>₹{{f.price}}</h5>
          <form method="POST" action="/add/{{f.id}}">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <input type="number" name="quantity"
            value="1" min="1" class="form-control mb-2">
            <button class="btn btn-danger">Add to Cart</button>
          </form>
        </div>
      </div>
    {% endfor %}
    </div>
    """, restaurant=restaurant, foods=foods)


# ---------------- SHOPPING CART ----------------

@app.route("/add/<int:fid>", methods=["POST"])
@login_required
def add_cart(fid):
    db = connect()
    food = db.execute(
        "SELECT * FROM foods WHERE id=?", (fid,)
    ).fetchone()
    db.close()

    if not food:
        return "Food not found", 404

    cart = session.get("cart", {})
    key = str(fid)
    quantity = max(1, min(100, int(request.form.get("quantity", 1))))

    cart[key] = cart.get(key, 0) + quantity
    session["cart"] = cart
    flash("Food added to cart.")
    return redirect("/cart")


@app.route("/cart", methods=["GET", "POST"])
@login_required
def cart():
    if request.method == "POST":
        cart_data = session.get("cart", {})
        for fid in list(cart_data):
            value = request.form.get("qty_" + fid)
            if value is not None:
                cart_data[fid] = max(0, min(100, int(value)))
                if cart_data[fid] == 0:
                    del cart_data[fid]
        session["cart"] = cart_data

    db = connect()
    items = []
    total = 0

    for fid, qty in session.get("cart", {}).items():
        food = db.execute(
            "SELECT * FROM foods WHERE id=?", (fid,)
        ).fetchone()

        if food:
            subtotal = food["price"] * qty
            total += subtotal
            items.append({
                "id": fid,
                "name": food["name"],
                "price": food["price"],
                "qty": qty,
                "subtotal": subtotal
            })

    db.close()

    return page("""
    <h2>Shopping Cart</h2>
    <form method="POST">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <table class="table table-bordered bg-white">
      <tr><th>Food</th><th>Price</th><th>Quantity</th><th>Total</th></tr>
      {% for item in items %}
      <tr>
        <td>{{item.name}}</td>
        <td>₹{{item.price}}</td>
        <td><input type="number" min="0" max="100"
        name="qty_{{item.id}}" value="{{item.qty}}"
        class="form-control"></td>
        <td>₹{{item.subtotal}}</td>
      </tr>
      {% endfor %}
    </table>
    <button class="btn btn-secondary">Update Cart</button>
    </form>

    <h4 class="mt-3">Grand Total: ₹{{total}}</h4>
    <a href="/checkout" class="btn btn-danger">Proceed to Checkout</a>
    """, items=items, total=total)


# ---------------- ORDER PLACEMENT ----------------

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_data = session.get("cart", {})

    if not cart_data:
        flash("Your cart is empty.")
        return redirect("/cart")

    db = connect()
    total = 0

    for fid, qty in cart_data.items():
        food = db.execute(
            "SELECT price FROM foods WHERE id=?", (fid,)
        ).fetchone()
        if food:
            total += food["price"] * qty

    user = db.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()

    if request.method == "POST":
        address = request.form["address"]
        method = request.form["payment"]

        order_id = "FOOD" + uuid.uuid4().hex[:8].upper()

        db.execute("""
        INSERT INTO orders
        (order_id,user_id,address,total,payment_method)
        VALUES(?,?,?,?,?)
        """, (order_id, session["user_id"], address, total, method))

        for fid, qty in cart_data.items():
            food = db.execute(
                "SELECT * FROM foods WHERE id=?", (fid,)
            ).fetchone()

            if food:
                db.execute("""
                INSERT INTO order_items
                (order_id,food_name,quantity,price)
                VALUES(?,?,?,?)
                """, (order_id, food["name"], qty, food["price"]))

        db.commit()
        session.pop("cart", None)
        db.close()

        return redirect("/pay/" + order_id)

    db.close()

    return page("""
    <h2>Checkout</h2>
    <h4>Total Amount: ₹{{total}}</h4>
    <form method="POST">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <label>Delivery Address</label>
      <textarea class="form-control mb-3"
      name="address" required>{{user.address or ''}}</textarea>

      <label>Payment Method</label>
      <select name="payment" class="form-control mb-3">
        <option value="UPI">UPI</option>
        <option value="Card">Credit / Debit Card</option>
        <option value="COD">Cash on Delivery</option>
      </select>

      <button class="btn btn-danger">Place Order</button>
    </form>
    """, total=total, user=user)


# ---------------- ONLINE PAYMENT ----------------

@app.route("/pay/<order_id>", methods=["GET", "POST"])
@login_required
def pay(order_id):
    db = connect()
    order = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"])
    ).fetchone()

    if not order:
        db.close()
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

        db.execute("""
        UPDATE orders SET payment_status=?, transaction_id=?
        WHERE order_id=?
        """, (status, transaction, order_id))

        db.commit()
        db.close()
        return redirect("/track/" + order_id)

    db.close()

    return page("""
    <h2>Payment</h2>
    <h4>Order ID: {{order.order_id}}</h4>
    <h4>Amount: ₹{{order.total}}</h4>
    <p>Payment Method: {{order.payment_method}}</p>
    <form method="POST">
      <button class="btn btn-success">Confirm Payment</button>
    </form>
    """, order=order)


# ---------------- MY ORDERS ----------------

@app.route("/orders")
@login_required
def orders():
    db = connect()
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()
    db.close()

    return page("""
    <h2>My Orders</h2>
    {% for o in orders %}
    <div class="card p-3">
      <h5>Order ID: {{o.order_id}}</h5>
      <p>Amount: ₹{{o.total}}</p>
      <p>Status: {{o.status}}</p>
      <p>Payment: {{o.payment_status}}</p>
      <a class="btn btn-danger"
      href="/track/{{o.order_id}}">Track Order</a>
    </div>
    {% else %}
    <p>No orders yet.</p>
    {% endfor %}
    """, orders=orders)


# ---------------- ORDER TRACKING ----------------

@app.route("/track/<order_id>")
@login_required
def track(order_id):
    db = connect()
    order = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"])
    ).fetchone()

    items = db.execute(
        "SELECT * FROM order_items WHERE order_id=?",
        (order_id,)
    ).fetchall() if order else []

    db.close()

    if not order:
        return "Order not found", 404

    return page("""
    <h2>Order Tracking</h2>
    <h5>Order ID: {{order.order_id}}</h5>
    <h4 class="text-success">{{order.status}}</h4>
    <p>Payment: {{order.payment_status}}</p>
    <p>Transaction ID: {{order.transaction_id or 'Not available'}}</p>
    <p>Delivery Partner: {{order.delivery_partner or 'Not assigned'}}</p>

    <h5>Order Items</h5>
    {% for i in items %}
      <p>{{i.food_name}} × {{i.quantity}} - ₹{{i.price * i.quantity}}</p>
    {% endfor %}

    <h5>Delivery Address</h5>
    <p>{{order.address}}</p>

    <div class="progress mt-3" style="height:25px">
      {% set stages = ['Received','Preparing','Picked Up','Delivered'] %}
      {% set index = stages.index(order.status) if order.status in stages else 0 %}
      <div class="progress-bar bg-success"
      style="width:{{((index+1)*25)}}%">
        {{order.status}}
      </div>
    </div>
    """, order=order, items=items)


# ---------------- DELIVERY MANAGEMENT ----------------

@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    if not session.get("is_admin"):
        return "Access Denied: Admin only", 403

    db = connect()

    if request.method == "POST":
        db.execute("""
        UPDATE orders
        SET status=?, delivery_partner=?
        WHERE order_id=?
        """, (
            request.form["status"],
            request.form["partner"],
            request.form["order_id"]
        ))
        db.commit()
        flash("Delivery details updated.")

    orders = db.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()

    db.close()

    return page("""
    <h2>Delivery Management Dashboard</h2>

    {% for o in orders %}
    <div class="card p-3">
      <h5>Order: {{o.order_id}}</h5>
      <p>Customer ID: {{o.user_id}}</p>
      <p>Address: {{o.address}}</p>
      <p>Current Status: {{o.status}}</p>
      <p>Partner: {{o.delivery_partner or 'Not assigned'}}</p>

      <form method="POST">
        <input type="hidden" name="order_id"
        value="{{o.order_id}}">

        <label>Delivery Partner</label>
        <input class="form-control mb-2" name="partner"
        value="{{o.delivery_partner or ''}}"
        placeholder="Partner name" required>

        <label>Update Status</label>
        <select class="form-control mb-2" name="status">
          <option>Received</option>
          <option>Preparing</option>
          <option>Picked Up</option>
          <option>Delivered</option>
        </select>

        <button class="btn btn-danger">Update Delivery</button>
      </form>
    </div>
    {% else %}
    <p>No orders available.</p>
    {% endfor %}
    """, orders=orders)


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)