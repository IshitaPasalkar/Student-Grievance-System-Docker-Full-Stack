from flask import render_template, redirect, url_for, request, flash
from app import app, db, bcrypt, login_manager
from models import User, Grievance, Response
from flask_login import login_user, logout_user, login_required, current_user

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        email = request.form['email']

        if not email.endswith("@mituniversity.edu.in"):
            flash("Only official MIT email allowed.")
            return redirect(url_for("register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.")
            return redirect(url_for("register"))

        hashed_pw = bcrypt.generate_password_hash(
            request.form['password']
        ).decode('utf-8')

        division = request.form.get('division').upper().strip()
        specialization = request.form.get('specialization') or "N/A"

        user = User(
            name=request.form['name'],
            email=email,
            password=hashed_pw,
            role=request.form['role'],
            school=request.form.get('school'),
            year=request.form.get('year'),
            division=division,
            specialization=specialization
        )

        db.session.add(user)
        db.session.commit()

        flash("Account created successfully!")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and not user.is_enabled:
            flash("Account is deactivated.")
            return redirect(url_for("login"))

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)

            if user.role == "student":
                return redirect(url_for("student_dashboard"))
            elif user.role == "teacher":
                return redirect(url_for("teacher_dashboard"))

        flash("Invalid credentials.")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))

@app.route("/delete-account", methods=["POST"])
@login_required
def delete_account():
    current_user.is_enabled = False
    db.session.commit()
    logout_user()
    flash("Account deactivated.")
    return redirect(url_for("home"))

@app.route("/student/dashboard")
@login_required
def student_dashboard():
    if current_user.role != "student":
        return redirect(url_for("home"))
    return render_template("student_dashboard.html")

@app.route("/teacher/dashboard")
@login_required
def teacher_dashboard():
    if current_user.role != "teacher":
        return redirect(url_for("home"))

    grievances = Grievance.query.join(User).filter(
        User.division == current_user.division
    ).all()

    return render_template("teacher_dashboard.html", grievances=grievances)

@app.route("/student/submit", methods=["GET", "POST"])
@login_required
def submit_grievance():

    if request.method == "POST":
        grievance = Grievance(
            student_id=current_user.id,
            category=request.form['category'],
            concern_to=request.form['concern_to'],
            description=request.form['description']
        )

        db.session.add(grievance)
        db.session.commit()

        return redirect(url_for("student_dashboard"))

    return render_template("submit_grievance.html")

@app.route("/student/my-grievances")
@login_required
def my_grievances():

    grievances = Grievance.query.filter_by(
        student_id=current_user.id
    ).all()

    return render_template("my_grievances.html", grievances=grievances)

@app.route("/teacher/respond/<int:grievance_id>", methods=["GET", "POST"])
@login_required
def respond_grievance(grievance_id):

    grievance = Grievance.query.get_or_404(grievance_id)

    if request.method == "POST":

        action = request.form['action']
        message = request.form.get('message', '')

        grievance.status = action

        response = Response(
            grievance_id=grievance.id,
            responder_id=current_user.id,
            message=message,
            action_taken=action
        )

        db.session.add(response)
        db.session.commit()

        return redirect(url_for("teacher_dashboard"))

    return render_template("respond_grievance.html", grievance=grievance)


@app.route("/admin/dashboard")
@login_required
def admin_dashboard():

    if current_user.role != "admin":
        return redirect(url_for("home"))

    users = User.query.all()
    grievances = Grievance.query.all()

    return render_template(
        "admin_dashboard.html",
        users=users,
        grievances=grievances
    )