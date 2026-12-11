
from flask import Flask, request, session, redirect, render_template_string, flash, jsonify
import sqlite3
import hashlib
import uuid
from functools import wraps

app = Flask(__name__)
app.secret_key = "food_microservices_secret"


# =====================================================
# DATABASE CONNECTION
# Each service owns its database
# =====================================================

def db(name):
    con = sqlite3.connect(name + ".db")
    con.row_factory = sqlite3.Row
    return con


def initialize():
    # USER SERVICE DATABASE
    con = db("users")
    con.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            address TEXT
        )
    """)
    con.commit()
    con.close()

    # RESTAURANT AND MENU SERVICE DATABASE
    con = db("restaurants")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS restaurants(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            cuisine TEXT
        );

        CREATE TABLE IF NOT EXISTS foods(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER,
            name TEXT,
            description TEXT,
            price REAL
        );
    """)

    if con.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
        con.executemany(
            "INSERT INTO restaurants(name,cuisine) VALUES(?,?)",
            [
                ("Spice Garden", "Indian"),
                ("Pizza Palace", "Italian"),
                ("Burger Hub", "Fast Food"),
                ("Food Corner", "Chinese")
            ]
        )

        con.executemany("""
            INSERT INTO foods(restaurant_id,name,description,price)
            VALUES(?,?,?,?)
        """, [
            (1, "Chicken Biryani", "Delicious chicken biryani", 180),
            (1, "Masala Dosa", "South Indian dosa", 80),
            (1, "Paneer Butter Masala", "Creamy paneer curry", 150),
            (2, "Margherita Pizza", "Cheese pizza", 200),
            (2, "Farmhouse Pizza", "Vegetable pizza", 250),
            (3, "Veg Burger", "Fresh vegetable burger", 100),
            (3, "Chicken Burger", "Crispy chicken burger", 150),
            (4, "Fried Rice", "Chinese fried rice", 120),
            (4, "Noodles", "Chinese noodles", 130)
        ])

    con.commit()
    con.close()

    # ORDER SERVICE DATABASE
    con = db("orders")
    con.executescript("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE,
            user_id INTEGER,
            address TEXT,
            total REAL,
            status TEXT DEFAULT 'Received'
        );

        CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            food_name TEXT,
            quantity INTEGER,
            price REAL
        );
    """)
    con.commit()
    con.close()

    # PAYMENT SERVICE DATABASE
    con = db("payments")
    con.execute("""
        CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            method TEXT,
            transaction_id TEXT,
            status TEXT
        )
    """)
    con.commit()
    con.close()

    # DELIVERY SERVICE DATABASE
    con = db("delivery")
    con.execute("""
        CREATE TABLE IF NOT EXISTS deliveries(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT,
            partner TEXT,
            status TEXT
        )
    """)
    con.commit()
    con.close()


# =====================================================
# COMMON HELPERS
# =====================================================

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return func(*args, **kwargs)
    return wrapper


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            return "Admin access required", 403
        return func(*args, **kwargs)
    return wrapper


def page(content, **data):
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>FoodExpress Microservices</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
        rel="stylesheet">
        <style>
            body {background:#f5f5f5}
            .navbar {background:#e74c3c}
            .navbar a {color:white!important}
            .container {margin-top:25px}
            .card {margin-bottom:15px}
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
      {% with messages = get_flashed_messages() %}
        {% for message in messages %}
          <div class="alert alert-info">{{message}}</div>
        {% endfor %}
      {% endwith %}
    """ + content + """
    </div>
    </body>
    </html>
    """
    return render_template_string(html, **data)


# =====================================================
# 1. USER MICROSERVICE
# Registration, Login and Profile
# =====================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        con = db("users")
        password = hashlib.sha256(
            request.form["password"].encode()
        ).hexdigest()

        try:
            con.execute("""
                INSERT INTO users(name,email,password)
                VALUES(?,?,?)
            """, (
                request.form["name"],
                request.form["email"],
                password
            ))
            con.commit()
            flash("Registration successful")
            return redirect("/login")
        except sqlite3.IntegrityError:
            flash("Email already registered")
        finally:
            con.close()

    return page("""
    <h2>User Registration</h2>
    <form method="POST">
      <input class="form-control mb-2" name="name"
      placeholder="Full Name" required>
      <input class="form-control mb-2" name="email"
      type="email" placeholder="Email" required>
      <input class="form-control mb-2" name="password"
      type="password" placeholder="Password" required>
      <button class="btn btn-danger">Register</button>
    </form>
    """)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = hashlib.sha256(
            request.form["password"].encode()
        ).hexdigest()

        con = db("users")
        user = con.execute("""
            SELECT * FROM users
            WHERE email=? AND password=?
        """, (request.form["email"], password)).fetchone()
        con.close()

        if user:
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["is_admin"] = user["email"] == "admin@food.com"
            return redirect("/")

        flash("Invalid login details")

    return page("""
    <h2>User Login</h2>
    <form method="POST">
      <input class="form-control mb-2" name="email"
      type="email" placeholder="Email" required>
      <input class="form-control mb-2" name="password"
      type="password" placeholder="Password" required>
      <button class="btn btn-danger">Login</button>
    </form>
    <p>Admin: admin@food.com / admin123</p>
    """)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    con = db("users")

    if request.method == "POST":
        con.execute("""
            UPDATE users SET name=?, address=? WHERE id=?
        """, (
            request.form["name"],
            request.form["address"],
            session["user_id"]
        ))
        con.commit()
        session["name"] = request.form["name"]
        flash("Profile updated")

    user = con.execute(
        "SELECT * FROM users WHERE id=?",
        (session["user_id"],)
    ).fetchone()
    con.close()

    return page("""
    <h2>My Profile</h2>
    <form method="POST">
      <input class="form-control mb-2" name="name"
      value="{{user.name}}" required>
      <input class="form-control mb-2"
      value="{{user.email}}" disabled>
      <textarea class="form-control mb-2" name="address"
      placeholder="Delivery Address">{{user.address or ''}}</textarea>
      <button class="btn btn-danger">Update Profile</button>
    </form>
    """, user=user)


# =====================================================
# 2. RESTAURANT MICROSERVICE
# =====================================================

@app.route("/")
def restaurants():
    search = request.args.get("search", "")
    con = db("restaurants")

    items = con.execute("""
        SELECT * FROM restaurants
        WHERE name LIKE ? OR cuisine LIKE ?
    """, (f"%{search}%", f"%{search}%")).fetchall()

    con.close()

    return page("""
    <h2>Restaurants</h2>
    <form class="d-flex mb-3">
      <input class="form-control" name="search"
      placeholder="Search restaurants">
      <button class="btn btn-danger">Search</button>
    </form>
    <div class="row">
    {% for r in items %}
      <div class="col-md-4">
        <div class="card p-3">
          <h4>{{r.name}}</h4>
          <p>{{r.cuisine}}</p>
          <a href="/menu/{{r.id}}" class="btn btn-danger">
          View Menu</a>
        </div>
      </div>
    {% endfor %}
    </div>
    """, items=items)


# =====================================================
# 3. MENU MICROSERVICE
# =====================================================

@app.route("/menu/<int:rid>")
def menu(rid):
    con = db("restaurants")
    restaurant = con.execute(
        "SELECT * FROM restaurants WHERE id=?", (rid,)
    ).fetchone()

    foods = con.execute(
        "SELECT * FROM foods WHERE restaurant_id=?", (rid,)
    ).fetchall()
    con.close()

    if not restaurant:
        return "Restaurant not found", 404

    return page("""
    <h2>{{restaurant.name}} Menu</h2>
    <div class="row">
    {% for f in foods %}
      <div class="col-md-4">
        <div class="card p-3">
          <h5>{{f.name}}</h5>
          <p>{{f.description}}</p>
          <h5>₹{{f.price}}</h5>
          <form method="POST" action="/cart/add/{{f.id}}">
            <input class="form-control mb-2" type="number"
            name="quantity" value="1" min="1">
            <button class="btn btn-danger">Add to Cart</button>
          </form>
        </div>
      </div>
    {% endfor %}
    </div>
    """, restaurant=restaurant, foods=foods)


# =====================================================
# 4. CART MICROSERVICE
# =====================================================

@app.route("/cart/add/<int:fid>", methods=["POST"])
@login_required
def add_cart(fid):
    con = db("restaurants")
    food = con.execute(
        "SELECT id FROM foods WHERE id=?", (fid,)
    ).fetchone()
    con.close()

    if not food:
        return "Food not found", 404

    cart = session.get("cart", {})
    key = str(fid)
    quantity = max(1, min(100, int(request.form.get("quantity", 1))))
    cart[key] = cart.get(key, 0) + quantity
    session["cart"] = cart

    flash("Food added to cart")
    return redirect("/cart")


@app.route("/cart", methods=["GET", "POST"])
@login_required
def cart():
    cart_data = session.get("cart", {})

    if request.method == "POST":
        for fid in list(cart_data):
            quantity = int(request.form.get("qty_" + fid, 0))
            if quantity <= 0:
                cart_data.pop(fid)
            else:
                cart_data[fid] = min(quantity, 100)
        session["cart"] = cart_data

    con = db("restaurants")
    items = []
    total = 0

    for fid, qty in cart_data.items():
        food = con.execute(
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

    con.close()

    return page("""
    <h2>Shopping Cart</h2>
    <form method="POST">
    <table class="table table-bordered bg-white">
      <tr><th>Food</th><th>Price</th><th>Quantity</th><th>Total</th></tr>
      {% for i in items %}
      <tr>
        <td>{{i.name}}</td>
        <td>₹{{i.price}}</td>
        <td><input class="form-control" type="number"
        min="0" max="100" name="qty_{{i.id}}" value="{{i.qty}}"></td>
        <td>₹{{i.subtotal}}</td>
      </tr>
      {% endfor %}
    </table>
    <button class="btn btn-secondary">Update Cart</button>
    </form>
    <h4>Grand Total: ₹{{total}}</h4>
    <a href="/checkout" class="btn btn-danger">Checkout</a>
    """, items=items, total=total)


# =====================================================
# 5. ORDER MICROSERVICE
# =====================================================

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_data = session.get("cart", {})

    if not cart_data:
        flash("Cart is empty")
        return redirect("/cart")

    con = db("restaurants")
    total = 0

    for fid, qty in cart_data.items():
        food = con.execute(
            "SELECT price FROM foods WHERE id=?", (fid,)
        ).fetchone()
        if food:
            total += food["price"] * qty

    con.close()

    userdb = db("users")
    user = userdb.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()
    userdb.close()

    if request.method == "POST":
        order_id = "FOOD" + uuid.uuid4().hex[:8].upper()
        address = request.form["address"]

        con = db("orders")
        con.execute("""
            INSERT INTO orders(order_id,user_id,address,total)
            VALUES(?,?,?,?)
        """, (order_id, session["user_id"], address, total))

        fooddb = db("restaurants")
        for fid, qty in cart_data.items():
            food = fooddb.execute(
                "SELECT * FROM foods WHERE id=?", (fid,)
            ).fetchone()

            if food:
                con.execute("""
                    INSERT INTO order_items
                    (order_id,food_name,quantity,price)
                    VALUES(?,?,?,?)
                """, (order_id, food["name"], qty, food["price"]))

        fooddb.close()
        con.commit()
        con.close()

        session.pop("cart", None)
        return redirect("/payment/" + order_id)

    return page("""
    <h2>Order Placement</h2>
    <h4>Total: ₹{{total}}</h4>
    <form method="POST">
      <textarea name="address" class="form-control mb-3"
      placeholder="Delivery Address" required>{{user.address or ''}}</textarea>
      <button class="btn btn-danger">Place Order</button>
    </form>
    """, total=total, user=user)


# =====================================================
# 6. PAYMENT MICROSERVICE
# =====================================================

@app.route("/payment/<order_id>", methods=["GET", "POST"])
@login_required
def payment(order_id):
    con = db("orders")
    order = con.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"])
    ).fetchone()
    con.close()

    if not order:
        return "Order not found", 404

    if request.method == "POST":
        method = request.form["method"]

        if method == "COD":
            status = "Pending"
            transaction = None
        else:
            # Demonstration only; no real money is charged.
            status = "Successful"
            transaction = "TXN" + uuid.uuid4().hex[:10].upper()

        con = db("payments")
        con.execute("""
            INSERT INTO payments(order_id,method,transaction_id,status)
            VALUES(?,?,?,?)
        """, (order_id, method, transaction, status))
        con.commit()
        con.close()

        return redirect("/track/" + order_id)

    return page("""
    <h2>Payment Service</h2>
    <h4>Order ID: {{order.order_id}}</h4>
    <h4>Amount: ₹{{order.total}}</h4>
    <form method="POST">
      <select name="method" class="form-control mb-3">
        <option value="UPI">UPI</option>
        <option value="Card">Debit / Credit Card</option>
        <option value="COD">Cash on Delivery</option>
      </select>
      <button class="btn btn-success">Confirm Payment</button>
    </form>
    """, order=order)


# =====================================================
# 7. TRACKING MICROSERVICE
# =====================================================

@app.route("/orders")
@login_required
def my_orders():
    con = db("orders")
    orders = con.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()
    con.close()

    return page("""
    <h2>My Orders</h2>
    {% for o in orders %}
    <div class="card p-3">
      <h5>{{o.order_id}}</h5>
      <p>Amount: ₹{{o.total}}</p>
      <p>Status: {{o.status}}</p>
      <a href="/track/{{o.order_id}}" class="btn btn-danger">
      Track Order</a>
    </div>
    {% else %}
    <p>No orders found.</p>
    {% endfor %}
    """, orders=orders)


@app.route("/track/<order_id>")
@login_required
def track(order_id):
    con = db("orders")
    order = con.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"])
    ).fetchone()

    if not order:
        con.close()
        return "Order not found", 404

    items = con.execute(
        "SELECT * FROM order_items WHERE order_id=?", (order_id,)
    ).fetchall()
    con.close()

    paymentdb = db("payments")
    payment = paymentdb.execute(
        "SELECT * FROM payments WHERE order_id=? ORDER BY id DESC LIMIT 1",
        (order_id,)
    ).fetchone()
    paymentdb.close()

    deliverydb = db("delivery")
    delivery = deliverydb.execute(
        "SELECT * FROM deliveries WHERE order_id=? ORDER BY id DESC LIMIT 1",
        (order_id,)
    ).fetchone()
    deliverydb.close()

    return page("""
    <h2>Order Tracking</h2>
    <h5>Order ID: {{order.order_id}}</h5>
    <h4 class="text-success">{{order.status}}</h4>

    <h5>Ordered Items</h5>
    {% for i in items %}
      <p>{{i.food_name}} × {{i.quantity}} - ₹{{i.price*i.quantity}}</p>
    {% endfor %}

    <h5>Payment Status</h5>
    <p>{{payment.status if payment else 'Not processed'}}</p>
    <p>Transaction: {{payment.transaction_id or 'N/A' if payment else 'N/A'}}</p>

    <h5>Delivery Partner</h5>
    <p>{{delivery.partner if delivery else 'Not assigned'}}</p>

    <h5>Delivery Status</h5>
    <p>{{delivery.status if delivery else 'Waiting for assignment'}}</p>

    <h5>Address</h5>
    <p>{{order.address}}</p>
    """, order=order, items=items, payment=payment, delivery=delivery)


# =====================================================
# 8. DELIVERY MICROSERVICE
# =====================================================

@app.route("/admin", methods=["GET", "POST"])
@login_required
@admin_required
def delivery_admin():
    if request.method == "POST":
        order_id = request.form["order_id"]
        partner = request.form["partner"]
        status = request.form["status"]

        # Update order tracking service
        con = db("orders")
        con.execute(
            "UPDATE orders SET status=? WHERE order_id=?",
            (status, order_id)
        )
        con.commit()
        con.close()

        # Update delivery service
        con = db("delivery")
        old = con.execute(
            "SELECT id FROM deliveries WHERE order_id=?",
            (order_id,)
        ).fetchone()

        if old:
            con.execute("""
                UPDATE deliveries SET partner=?,status=?
                WHERE order_id=?
            """, (partner, status, order_id))
        else:
            con.execute("""
                INSERT INTO deliveries(order_id,partner,status)
                VALUES(?,?,?)
            """, (order_id, partner, status))

        con.commit()
        con.close()
        flash("Delivery updated successfully")

    con = db("orders")
    orders = con.execute(
        "SELECT * FROM orders ORDER BY id DESC"
    ).fetchall()
    con.close()

    deliverydb = db("delivery")
    deliveries = {
        d["order_id"]: d
        for d in deliverydb.execute("SELECT * FROM deliveries").fetchall()
    }
    deliverydb.close()

    return page("""
    <h2>Delivery Management Service</h2>
    {% for o in orders %}
    <div class="card p-3">
      <h5>Order: {{o.order_id}}</h5>
      <p>Customer ID: {{o.user_id}}</p>
      <p>Address: {{o.address}}</p>
      <p>Status: {{o.status}}</p>
      <p>Partner: {{deliveries[o.order_id].partner
      if o.order_id in deliveries else 'Not assigned'}}</p>

      <form method="POST">
        <input type="hidden" name="order_id" value="{{o.order_id}}">
        <input class="form-control mb-2" name="partner"
        placeholder="Delivery Partner" required>

        <select class="form-control mb-2" name="status">
          <option>Received</option>
          <option>Preparing</option>
          <option>Picked Up</option>
          <option>Delivered</option>
        </select>

        <button class="btn btn-danger">Update Delivery</button>
      </form>
    </div>
    {% endfor %}
    """, orders=orders, deliveries=deliveries)


# =====================================================
# SERVICE HEALTH ENDPOINTS
# =====================================================

@app.route("/api/health")
def health():
    return jsonify({
        "application": "Food Ordering Microservices",
        "services": {
            "user": "running",
            "restaurant": "running",
            "menu": "running",
            "cart": "running",
            "order": "running",
            "payment": "running",
            "tracking": "running",
            "delivery": "running"
        }
    })


# =====================================================
# START APPLICATION
# =====================================================

if __name__ == "__main__":
    initialize()
    app.run(debug=True)
