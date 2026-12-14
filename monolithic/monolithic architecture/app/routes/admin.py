"""Admin routes (delivery management)"""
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
from app.models import get_db_connection, Order

admin_bp = Blueprint("admin", __name__)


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


@admin_bp.route("/admin", methods=["GET", "POST"])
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
            UPDATE orders SET status=?, delivery_partner=? WHERE order_id=?
            """,
                (status, partner, order_id),
            )
            db.commit()
            flash("Delivery details updated.", "success")

    # Get total count for pagination
    total_orders = db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_pages = (total_orders + per_page - 1) // per_page

    orders_rows = db.execute(
        "SELECT * FROM orders ORDER BY id DESC LIMIT ? OFFSET ?", (per_page, offset)
    ).fetchall()
    orders_list = [Order.from_row(o) for o in orders_rows]

    return render_template(
        "admin.html", orders=orders_list, page=page, total_pages=total_pages
    )
