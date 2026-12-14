"""Order routes (payment, tracking, history)"""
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
from app.models import get_db_connection, Order, OrderItem
import uuid

orders_bp = Blueprint("orders", __name__)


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


@orders_bp.route("/pay/<order_id>", methods=["GET", "POST"])
@login_required
def pay(order_id):
    db = get_db()
    order_row = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"]),
    ).fetchone()

    order = Order.from_row(order_row) if order_row else None

    if not order:
        return "Order not found", 404

    if request.method == "POST":
        if order.payment_method == "COD":
            status = "Pending"
            transaction = None
        else:
            status = "Successful"
            transaction = "TXN" + uuid.uuid4().hex[:10].upper()

        db.execute(
            """
        UPDATE orders SET payment_status=?, transaction_id=? WHERE order_id=?
        """,
            (status, transaction, order_id),
        )
        db.commit()
        return redirect(url_for("orders.track", order_id=order_id))

    return render_template("pay.html", order=order)


@orders_bp.route("/orders")
@login_required
def orders():
    db = get_db()
    orders_rows = db.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (session["user_id"],)
    ).fetchall()
    orders_list = [Order.from_row(o) for o in orders_rows]

    return render_template("orders.html", orders=orders_list)


@orders_bp.route("/track/<order_id>")
@login_required
def track(order_id):
    db = get_db()
    order_row = db.execute(
        "SELECT * FROM orders WHERE order_id=? AND user_id=?",
        (order_id, session["user_id"]),
    ).fetchone()

    order = Order.from_row(order_row) if order_row else None

    items_rows = (
        db.execute("SELECT * FROM order_items WHERE order_id=?", (order_id,)).fetchall()
        if order
        else []
    )
    items = [OrderItem.from_row(i) for i in items_rows]

    if not order:
        return "Order not found", 404

    return render_template("track.html", order=order, items=items)
