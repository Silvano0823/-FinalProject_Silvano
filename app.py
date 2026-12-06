
import os
from flask import Flask, render_template, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required
)

from models import db, User
from forms import RegisterForm, LoginForm, LogoutForm
from analysis_helpers import (
    load_analysis_data,
    get_analysis_statistics,
    get_dataset_preview
)

# Create Flask application
app = Flask(
    __name__,
    instance_relative_config=True
)

os.makedirs(app.instance_path, exist_ok=True)
app.config.from_pyfile("config.py")

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db.init_app(app)

# Initialize login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to access this page."

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Create database tables
with app.app_context():
    db.create_all()


# Home page
@app.route("/")
def home():
    return render_template("home.html")
# About and Methodology
@app.route("/about")
def about():
    return render_template("about.html")
# Dataset and Analysis
@app.route("/analysis")
@login_required
def analysis():
    df, threshold = load_analysis_data()

    stats = get_analysis_statistics(df, threshold)
    preview = get_dataset_preview(df)

    return render_template(
        "analysis.html",
        stats=stats,
        preview=preview.to_html(
            index=False,
            classes="table table-striped table-bordered",
            border=0
        )
    )

# Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        existing_user = User.query.filter(
            (User.username == form.username.data) |
            (User.email == form.email.data)
        ).first()

        if existing_user:
            flash("Username or email already exists.", "danger")
            return render_template("register.html", form=form)

        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Account created successfully! Please sign in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)


# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(
            username=form.username.data
        ).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html", form=form)


# Protected dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    logout_form = LogoutForm()
    return render_template(
        "dashboard.html",
        logout_form=logout_form
    )


# Logout (POST only)
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    form = LogoutForm()

    if form.validate_on_submit():
        logout_user()
        flash("You have signed out successfully.", "success")
        return redirect(url_for("login"))

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
