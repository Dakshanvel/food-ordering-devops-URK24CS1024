"""Authentication routes"""
from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    session,
    render_template,
    flash,
    current_app,
)
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import get_db_connection, User
from app.utils import validate_name, validate_email, validate_password

auth_bp = Blueprint("auth", __name__)


def get_db():
    """Get database connection from Flask's g object"""
    from flask import g

    if "db" not in g:
        g.db = get_db_connection(current_app.config["DATABASE"])
    return g.db


@auth_bp.route("/register", methods=["GET", "POST"])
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
            return redirect(url_for("auth.login"))
        except Exception:
            flash("Email already registered.", "error")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html")

        db = get_db()
        user_row = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()

        user = User.from_row(user_row) if user_row else None

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            session["name"] = user.name
            session["is_admin"] = user.is_admin
            session.permanent = remember
            flash("Login successful!", "success")
            return redirect(url_for("main.home"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.pop("cart", None)
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))
