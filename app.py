import os
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from credit_engine import analyse_credit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-key")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///creditwise.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    monthly_income = db.Column(db.Float, default=50000)
    card_limit = db.Column(db.Float, default=100000)
    card_balance = db.Column(db.Float, default=25000)
    monthly_payment = db.Column(db.Float, default=5000)
    missed_payments = db.Column(db.Integer, default=0)
    loan_balance = db.Column(db.Float, default=0)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
            return render_template("register.html")
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "error")
            return render_template("register.html")
        user = User(name=name, email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Your account is ready. Let's review your credit health.", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    analysis = analyse_credit(
        card_limit=current_user.card_limit,
        card_balance=current_user.card_balance,
        missed_payments=current_user.missed_payments,
        loan_balance=current_user.loan_balance,
        monthly_income=current_user.monthly_income
    )
    return render_template("dashboard.html", analysis=analysis, today=date.today())

@app.route("/profile", methods=["POST"])
@login_required
def profile():
    try:
        income = float(request.form["monthly_income"])
        limit = float(request.form["card_limit"])
        balance = float(request.form["card_balance"])
        missed = int(request.form["missed_payments"])
        loan = float(request.form["loan_balance"])
        if min(income, limit, balance, missed, loan) < 0 or balance > limit or missed > 50:
            raise ValueError
    except (ValueError, KeyError):
        flash("Please enter valid non-negative numbers. Card balance cannot exceed the limit.", "error")
        return redirect(url_for("dashboard"))
    current_user.monthly_income = income
    current_user.card_limit = limit
    current_user.card_balance = balance
    current_user.missed_payments = missed
    current_user.loan_balance = loan
    db.session.commit()
    flash("Your financial details have been updated.", "success")
    return redirect(url_for("dashboard"))

@app.route("/api/simulate", methods=["POST"])
@login_required
def simulate():
    payload = request.get_json(silent=True) or {}
    try:
        balance = float(payload.get("balance", current_user.card_balance))
        missed = int(payload.get("missed", current_user.missed_payments))
        if balance < 0 or balance > current_user.card_limit or missed < 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Enter valid simulation values."}), 400
    result = analyse_credit(current_user.card_limit, balance, missed,
                            current_user.loan_balance, current_user.monthly_income)
    return jsonify({"utilisation": result["utilisation"], "rating": result["rating"],
                    "score": result["score"], "message": result["score_note"]})

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
