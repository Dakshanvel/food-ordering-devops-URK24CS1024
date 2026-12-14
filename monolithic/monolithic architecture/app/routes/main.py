"""Main routes (home, restaurants, profile)"""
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
from app.models import get_db_connection, Restaurant, Food
from app.utils import validate_name, validate_address

main_bp = Blueprint("main", __name__)


def get_db():
    """Get database connection from Flask's g object"""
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


@main_bp.route("/")
def home():
    db = get_db()
    search = request.args.get("search", "").strip()

    if search:
        search_lower = f"%{search.lower()}%"
        restaurants = db.execute(
            "SELECT * FROM restaurants WHERE LOWER(name) LIKE ? OR LOWER(cuisine) LIKE ?",
            (search_lower, search_lower),
        ).fetchall()
    else:
        restaurants = db.execute("SELECT * FROM restaurants").fetchall()

    return render_template("home.html", restaurants=restaurants, search=search)


@main_bp.route("/restaurant/<int:rid>")
def restaurant(rid):
    db = get_db()
    restaurant_row = db.execute(
        "SELECT * FROM restaurants WHERE id=?", (rid,)
    ).fetchone()
    restaurant = Restaurant.from_row(restaurant_row) if restaurant_row else None

    foods_rows = db.execute(
        "SELECT * FROM foods WHERE restaurant_id=?", (rid,)
    ).fetchall()
    foods = [Food.from_row(f) for f in foods_rows]

    if not restaurant:
        return "Restaurant not found", 404

    return render_template("restaurant.html", restaurant=restaurant, foods=foods)


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()

    if request.method == "POST":
        if request.form.get("delete_account") == "confirm":
            user_id = session["user_id"]

            orders = db.execute(
                "SELECT order_id FROM orders WHERE user_id=?", (user_id,)
            ).fetchall()
            for order in orders:
                db.execute(
                    "DELETE FROM order_items WHERE order_id=?", (order["order_id"],)
                )
            db.execute("DELETE FROM orders WHERE user_id=?", (user_id,))
            db.execute("DELETE FROM users WHERE id=?", (user_id,))
            db.commit()

            session.clear()
            flash("Your account has been deleted.", "success")
            return redirect(url_for("main.home"))

        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()

        valid, msg = validate_name(name)
        if not valid:
            flash(msg, "error")
            return redirect(url_for("main.profile"))

        valid, msg = validate_address(address)
        if not valid:
            flash(msg, "error")
            return redirect(url_for("main.profile"))

        db.execute(
            "UPDATE users SET name=?, address=? WHERE id=?",
            (name, address, session["user_id"]),
        )
        db.commit()
        session["name"] = name
        flash("Profile updated.", "success")

    user_row = db.execute(
        "SELECT * FROM users WHERE id=?", (session["user_id"],)
    ).fetchone()
    return render_template("profile.html", user=user_row)
