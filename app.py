from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import webbrowser
from threading import Timer

app = Flask(__name__)
app.secret_key = "secretkey"

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- MODELS --------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    skills = db.Column(db.String(300), nullable=False)

# Create database
with app.app_context():
    db.create_all()

# -------------------- ROUTES --------------------

@app.route('/')
def home():
    return render_template("home.html")

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return "Username already exists! Please choose another."

        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template("register.html")

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            session['user'] = user.username
            return redirect(url_for('dashboard'))

    return render_template("login.html")

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        return render_template("dashboard.html", user=session['user'])
    return redirect(url_for('login'))

@app.route('/match', methods=['GET', 'POST'])
def match():
    matched_jobs = []
    if request.method == 'POST':
        user_skills = request.form['skills'].lower().split(',')
        all_jobs = Job.query.all()

        for job in all_jobs:
            job_skills = job.skills.lower().split(',')
            if any(skill.strip() in job_skills for skill in user_skills):
                matched_jobs.append(job)

    return render_template("match.html", jobs=matched_jobs)

# Post Job
@app.route('/post_job', methods=['GET', 'POST'])
def post_job():
    if request.method == 'POST':
        title = request.form['title']
        skills = request.form['skills']

        new_job = Job(title=title, skills=skills)
        db.session.add(new_job)
        db.session.commit()

        return redirect(url_for('dashboard'))

    return render_template("post_job.html")

# Logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))

# -------------------- AUTO-OPEN BROWSER --------------------

def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

# -------------------- RUN --------------------

if __name__ == "__main__":
    # Open browser after 1 second
    Timer(1, open_browser).start()
    app.run(debug=True)
