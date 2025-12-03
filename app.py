from flask import Flask, render_template, redirect, url_for, request, session, flash
from functools import wraps

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.secret_key = "your_secret_key_here"  # Replace with a strong secret key
# Add these after app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:@localhost:5432/HR_system'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # e.g., admin, hr, applicant

# Employee model
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    salary = db.Column(db.Integer, nullable=False)
    hire_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)

# Dummy in-memory users
users = {
    "admin": "admin123",
    "hr": "hr123"
}

# Decorator to protect routes
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("You must login first!", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# Dashboard (public)
@app.route("/")
@app.route("/dashboard")
def dashboard():
    total_employees = Employee.query.count()
    total_departments = db.session.query(Employee.department).distinct().count()
    avg_salary = db.session.query(db.func.avg(Employee.salary)).scalar()

    # Recent hires (latest 5)
    recent_hires = Employee.query.order_by(Employee.hire_date.desc()).limit(5).all()

    return render_template("dashboard.html",
                           total_employees=total_employees,
                           total_departments=total_departments,
                           avg_salary=int(avg_salary),
                           recent_hires=recent_hires,
                           user=session.get("user"))

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session["user"] = user.username
            session["role"] = user.role
            flash("Logged in successfully!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials", "danger")
    return render_template("login.html")
# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users:
            flash("Username already exists", "danger")
        else:
            users[username] = password
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", user=session.get("user"))

# Logout
@app.route("/logout")
@login_required
def logout():
    session.pop("user", None)
    flash("Logged out successfully!", "success")
    return redirect(url_for("dashboard"))

# Protected pages
@app.route("/admin")
@login_required
def admin_dashboard():
    return render_template("admin_dashboard.html", user=session.get("user"))

@app.route("/hr")
@login_required
def hr():
    return render_template("hr.html", user=session.get("user"))

@app.route("/applicant")
@login_required
def applicant():
    return render_template("applicant.html", user=session.get("user"))

if __name__ == "__main__":
    app.run(debug=True)
