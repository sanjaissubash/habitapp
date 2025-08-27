from flask import Blueprint, render_template, redirect, url_for, flash, request
from .. import db
from ..models import User, Habit, HabitLog
from .forms import SignupForm, LoginForm, HabitForm
from flask_login import login_user, logout_user, login_required, current_user

main_bp = Blueprint("main", __name__, template_folder="templates")

@main_bp.route('/')
def index():
    return render_template('main/index.html')

@main_bp.route('/dashboard', methods=["GET", "POST"])
@login_required
def dashboard():
    """
    Dashboard page:
    - Show HabitForm
    - Handle new habit submission
    - List current user's habits
    """
    form = HabitForm()

    if form.validate_on_submit():
        # Create new habit linked to the logged-in user
        new_habit = Habit(
            user_id=current_user.id,
            name=form.name.data,
            type=form.type.data,
            frequency=form.frequency.data,
            count=form.count.data,
            reward=form.reward.data or None,
            cue=form.cue.data or None,
            purpose=form.purpose.data or None,
            notes=form.notes.data or None,
        )

        db.session.add(new_habit)
        db.session.commit()

        flash("Habit added successfully!", "success")
        return redirect(url_for("main.dashboard"))  # redirect to avoid resubmission

    # Query habits for this user
    habits = Habit.query.filter_by(user_id=current_user.id).all()

    return render_template("main/dashboard.html", form=form, habits=habits)

@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in successfully!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.dashboard"))
        else:
            flash("Invalid email or password", "danger")
    return render_template("main/login.html", form=form)

@main_bp.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        # Check if email already exists
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for("main.signup"))

        # Create new user
        new_user = User(
            email=form.email.data,
            username=form.username.data or None,
        )
        new_user.set_password(form.password.data)

        db.session.add(new_user)
        db.session.commit()

        flash("Signup successful! You can now log in.", "success")
        return redirect(url_for("main.login"))

    return render_template("main/signup.html", form=form)

@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.login"))
