import json
from datetime import datetime, date
from functools import wraps
from pathlib import Path

from flask import Flask, render_template, redirect, url_for, flash, request, abort, send_file
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func

from config import Config
from services.health_analysis import analyze_health, calculate_bmi
from services.report_generator import create_health_report

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    checkups = db.relationship("Checkup", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Checkup(db.Model):
    __tablename__ = "checkups"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    age = db.Column(db.Integer, nullable=False)
    height = db.Column(db.Float, nullable=False)  # centimetres
    weight = db.Column(db.Float, nullable=False)  # kilograms
    bmi = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float)
    heart_rate = db.Column(db.Integer)
    systolic_bp = db.Column(db.Integer)
    diastolic_bp = db.Column(db.Integer)
    symptoms = db.Column(db.Text, nullable=False, default="[]")


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.template_filter("from_json")
def from_json_filter(value):
    try:
        return json.loads(value or "[]")
    except (TypeError, ValueError):
        return []


def parse_optional_float(value, label, minimum, maximum):
    if value is None or value.strip() == "":
        return None
    try:
        number = float(value)
    except ValueError:
        raise ValueError(f"{label} must be a number.")
    if not minimum <= number <= maximum:
        raise ValueError(f"{label} must be between {minimum} and {maximum}.")
    return number


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not name or len(name) > 100:
            flash("Please enter a name (maximum 100 characters).", "danger")
        elif len(email) > 120 or "@" not in email:
            flash("Please enter a valid email address.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "warning")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Your account has been created.", "success")
            return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=bool(request.form.get("remember")))
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    checkups = Checkup.query.filter_by(user_id=current_user.id).order_by(Checkup.date.desc()).limit(5).all()
    total = Checkup.query.filter_by(user_id=current_user.id).count()
    latest = checkups[0] if checkups else None
    trend = Checkup.query.filter_by(user_id=current_user.id).order_by(Checkup.date.asc()).all()
    chart_data = {
        "labels": [c.date.strftime("%d %b") for c in trend],
        "bmi": [round(c.bmi, 1) for c in trend],
        "weight": [round(c.weight, 1) for c in trend],
        "heart_rate": [c.heart_rate for c in trend]
    }
    return render_template("dashboard.html", recent=checkups, total=total, latest=latest,
                           chart_data=json.dumps(chart_data))


@app.route("/checkup", methods=["GET", "POST"])
@login_required
def checkup():
    symptoms_data = json.loads((Path(app.root_path) / "data" / "symptoms.json").read_text(encoding="utf-8"))
    if request.method == "POST":
        try:
            age = int(request.form.get("age", ""))
            height = float(request.form.get("height", ""))
            weight = float(request.form.get("weight", ""))
            if not 1 <= age <= 120:
                raise ValueError("Age must be between 1 and 120.")
            if not 50 <= height <= 250:
                raise ValueError("Height must be between 50 and 250 cm.")
            if not 2 <= weight <= 400:
                raise ValueError("Weight must be between 2 and 400 kg.")
            temperature = parse_optional_float(request.form.get("temperature", ""), "Temperature", 30, 45)
            hr_value = parse_optional_float(request.form.get("heart_rate", ""), "Heart rate", 20, 250)
            sys_value = parse_optional_float(request.form.get("systolic_bp", ""), "Systolic blood pressure", 50, 300)
            dia_value = parse_optional_float(request.form.get("diastolic_bp", ""), "Diastolic blood pressure", 30, 200)
            if (sys_value is None) != (dia_value is None):
                raise ValueError("Enter both systolic and diastolic blood pressure, or leave both blank.")
            if sys_value is not None and dia_value >= sys_value:
                raise ValueError("Diastolic pressure should be lower than systolic pressure.")
            allowed = {item["id"] for item in symptoms_data}
            selected = request.form.getlist("symptoms")
            if any(s not in allowed for s in selected):
                raise ValueError("Invalid symptom selection.")
            bmi, bmi_category = calculate_bmi(height, weight)
            result = analyze_health(selected, symptoms_data, temperature, hr_value, sys_value, dia_value, bmi_category)
            record = Checkup(user_id=current_user.id, age=age, height=height, weight=weight,
                             bmi=bmi, temperature=temperature,
                             heart_rate=int(hr_value) if hr_value is not None else None,
                             systolic_bp=int(sys_value) if sys_value is not None else None,
                             diastolic_bp=int(dia_value) if dia_value is not None else None,
                             symptoms=json.dumps(selected))
            db.session.add(record)
            db.session.commit()
            return render_template("results.html", record=record, result=result)
        except (ValueError, TypeError) as exc:
            flash(str(exc), "danger")
    return render_template("checkup.html", symptoms=symptoms_data)


@app.route("/history")
@login_required
def history():
    records = Checkup.query.filter_by(user_id=current_user.id).order_by(Checkup.date.desc()).all()
    return render_template("history.html", records=records)


@app.route("/report/<int:checkup_id>")
@login_required
def report(checkup_id):
    record = Checkup.query.filter_by(id=checkup_id, user_id=current_user.id).first_or_404()
    symptoms_data = json.loads((Path(app.root_path) / "data" / "symptoms.json").read_text(encoding="utf-8"))
    selected = json.loads(record.symptoms)
    bmi, category = calculate_bmi(record.height, record.weight)
    result = analyze_health(selected, symptoms_data, record.temperature, record.heart_rate,
                            record.systolic_bp, record.diastolic_bp, category)
    pdf = create_health_report(current_user, record, result)
    return send_file(pdf, as_attachment=True, download_name=f"health-report-{record.id}.pdf",
                     mimetype="application/pdf")


@app.errorhandler(404)
def not_found(_error):
    return render_template("base.html", standalone_message="The requested page or record was not found."), 404


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])