"""Shopping cart routes"""
from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    session,
    render_template,
    flash,
    current_app,
    g,
)
from app.models import get_db_connection, Food
from app.utils import validate_quantity, validate_address

cart_bp = Blueprint("cart", __name__)


def get_db():
    if "db" not in g:
        g.db = get_db_connection(current_app.config["DATABASE"])
    return g.db


def login_required(func):
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)

    return wrapper


@cart_bp.route("/add/<int:fid>", methods=["POST"])
@login_required
def add_cart(fid):
    db = get_db()
    food_row = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()
    food = Food.from_row(food_row) if food_row else None

    if not food:
        return "Food not found", 404

    valid, msg, quantity = validate_quantity(request.form.get("quantity", "1"))
    if not valid:
        flash(msg, "error")
        return redirect(url_for("main.restaurant", rid=food.restaurant_id))

    cart = session.get("cart", {})
    key = str(fid)

    cart[key] = cart.get(key, 0) + quantity
    session["cart"] = cart
    flash("Food added to cart.", "success")
    return redirect(url_for("cart.cart"))


@cart_bp.route("/cart", methods=["GET", "POST"])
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
        food_row = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()
        food = Food.from_row(food_row) if food_row else None

        if food:
            subtotal = food.price * qty
            total += subtotal
            items.append(
                {
                    "id": fid,
                    "name": food.name,
                    "price": food.price,
                    "qty": qty,
                    "subtotal": subtotal,
                    "image_url": food.image_url,
                }
            )

    return render_template("cart.html", items=items, total=total)


@cart_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart_data = session.get("cart", {})

    if not cart_data:
        flash("Your cart is empty.", "error")
        return redirect(url_for("cart.cart"))

    db = get_db()
    total = 0
    order_items = []

    for fid, qty in cart_data.items():
        food_row = db.execute("SELECT * FROM foods WHERE id=?", (fid,)).fetchone()
        food = Food.from_row(food_row) if food_row else None
        if food:
            subtotal = food.price * qty
            total += subtotal
            order_items.append(
                {
                    "name": food.name,
                    "quantity": qty,
                    "price": food.price,
                    "subtotal": subtotal,
                }
            )

    user_row = db.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        method = request.form.get("payment", "")

        valid, msg = validate_address(address)
        if not valid:
            flash(msg, "error")
            return render_template(
                "checkout.html", total=total, user=user_row, order_items=order_items
            )

        if method not in ("UPI", "Card", "COD"):
            flash("Invalid payment method.", "error")
            return render_template(
                "checkout.html", total=total, user=user_row, order_items=order_items
            )

        import uuid

        order_id = "FOOD" + uuid.uuid4().hex[:8].upper()

        db.execute(
            """
        INSERT INTO orders (order_id,user_id,address,total,payment_method)
        VALUES(?,?,?,?,?)
        """,
            (order_id, session["user_id"], address, total, method),
        )

        for item in order_items:
            db.execute(
                """
            INSERT INTO order_items (order_id,food_name,quantity,price)
            VALUES(?,?,?,?)
            """,
                (order_id, item["name"], item["quantity"], item["price"]),
            )

        db.commit()
        session.pop("cart", None)

        items_summary = ", ".join(
            [f"{item['name']} × {item['quantity']}" for item in order_items]
        )
        flash(
            f"Order {order_id} placed successfully! Items: {items_summary}. Total: ₹{total:.2f}",
            "success",
        )

        return redirect(url_for("orders.pay", order_id=order_id))

    return render_template(
        "checkout.html", total=total, user=user_row, order_items=order_items
    )
