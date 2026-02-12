from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super_secret_key"

DATABASE = "career_expert.db"

# =========================
# ADMIN CHECK
# =========================
def admin_required():
    if 'role' not in session or session['role'] != 'admin':
        flash("Admin only access")
        return False
    return True


# =========================
# DATABASE
# =========================
# Helper function to get a database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database with tables for users, jobs, and diseases (for expert system)
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password_hash TEXT,
            role TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()


# =========================
# SEED JOBS (MORE ADDED)
# =========================
def seed_jobs():
    conn = get_db_connection()

    count = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]

    if count == 0:
        jobs = [

            ("Teacher", "Educate and guide students."),
            ("HR Officer", "Manage hiring and staff relations."),
            ("Sales Executive", "Sell products and services."),
            ("Accountant", "Manage financial records."),
            ("Graphic Designer", "Create visual designs."),
            ("Nurse", "Provide healthcare support."),
            ("Construction Supervisor", "Lead construction teams."),
            ("Content Writer", "Write media content."),
            ("Customer Service Officer", "Support customers."),
            ("Operations Manager", "Manage operations."),
            ("Administrative Assistant", "Office support tasks."),

            # NEW JOBS
            ("Software Developer", "Build software systems."),
            ("Data Analyst", "Analyze business data."),
            ("Digital Marketer", "Promote online brands."),
            ("UI/UX Designer", "Design user interfaces."),
            ("Project Manager", "Lead project teams."),
            ("Fitness Trainer", "Train and guide clients."),
            ("Lab Technician", "Work in medical labs."),
            ("Mechanical Technician", "Maintain machines.")
        ]

        conn.executemany(
            "INSERT INTO jobs (title, description) VALUES (?,?)",
            jobs
        )
        conn.commit()

    conn.close()


# =========================
# EXPERT MATCH ENGINE (IMPROVED)
# =========================
# This route processes the talent form, applies the expert system rules, and returns matched jobs with scores. The rules have been expanded to include more jobs and criteria for better matching.
@app.route('/expert_match', methods=['POST'])
def expert_match():

    if 'user_id' not in session:
        return redirect(url_for('index'))

    facts = request.form.to_dict()
    results = []

    rules = {

        "Teacher": {
            "education": ["Bachelor", "Master"],
            "talent_speaking": "Yes",
            "talent_empathy": "Yes",
            "work_method": "Teamwork"
        },

        "HR Officer": {
            "talent_communication": "Yes",
            "talent_empathy": "Yes",
            "work_method": "Teamwork"
        },

        "Sales Executive": {
            "talent_speaking": "Yes",
            "environment": "Service"
        },

        "Accountant": {
            "talent_math": "Yes",
            "work_method": "Analytical"
        },

        "Graphic Designer": {
            "talent_art": "Yes",
            "work_method": "Creative"
        },

        "Nurse": {
            "talent_empathy": "Yes",
            "environment": "Healthcare"
        },

        "Construction Supervisor": {
            "talent_hand": "Yes",
            "environment": "Industrial"
        },

        "Content Writer": {
            "talent_writing": "Yes",
            "work_method": "Creative"
        },

        "Customer Service Officer": {
            "talent_communication": "Yes",
            "environment": "Service"
        },

        "Operations Manager": {
            "education": ["Bachelor", "Master"],
            "experience": "Senior"
        },

        # NEW JOB RULES

        "Software Developer": {
            "talent_tech": "Yes",
            "work_method": "Analytical"
        },

        "Data Analyst": {
            "talent_math": "Yes",
            "talent_tech": "Yes"
        },

        "Digital Marketer": {
            "talent_communication": "Yes",
            "talent_writing": "Yes"
        },

        "UI/UX Designer": {
            "talent_art": "Yes",
            "talent_tech": "Yes"
        },

        "Project Manager": {
            "talent_communication": "Yes",
            "work_method": "Teamwork"
        },

        "Fitness Trainer": {
            "environment": "Fitness",
            "talent_speaking": "Yes"
        },

        "Lab Technician": {
            "environment": "Healthcare",
            "talent_tech": "Yes"
        },

        "Mechanical Technician": {
            "environment": "Industrial",
            "talent_hand": "Yes"
        }
    }
    

    # ===== SCORE MATCH =====

    for job, rule in rules.items():
        total = len(rule)
        matched = 0

        for key, val in rule.items():
            user_val = facts.get(key)

            if isinstance(val, list):
                if user_val in val:
                    matched += 1
            else:
                if user_val == val:
                    matched += 1

        score = int((matched / total) * 100)

        if score >= 40:
            results.append((job, score))

    if not results:
        results.append(("Administrative Assistant", 50))

    results.sort(key=lambda x: x[1], reverse=True)

    conn = get_db_connection()
    final_results = []

    for title, score in results:
        job = conn.execute(
            "SELECT * FROM jobs WHERE title=?",
            (title,)
        ).fetchone()

        if job:
            d = dict(job)
            d["match"] = score
            final_results.append(d)
    

    conn.close()

    return render_template("expert_result.html", results=final_results)


# =========================
# AUTH
# =========================
@app.route('/')
def index():
    return render_template('login.html')

# Signup route - creates new user with hashed password
@app.route('/signup', methods=['POST'])
def signup():
    email = request.form.get('email')
    password = request.form.get('password')

    hashed = generate_password_hash(password)
    role = 'admin' if email == 'admin@school.com' else 'user'

    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (email,password_hash,role) VALUES (?,?,?)",
            (email, hashed, role)
        )
        conn.commit()
        conn.close()
        flash("Account created")
    except sqlite3.IntegrityError:
        flash("Email exists")

    return redirect(url_for('index'))

# Login route - checks credentials and sets session
@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    ).fetchone()
    conn.close()

    if user and check_password_hash(user["password_hash"], password):
        session['user_id'] = user['id']
        session['role'] = user['role']
        return redirect(url_for('home'))

    flash("Invalid login")
    return redirect(url_for('index'))


# =========================
# PAGES
# =========================
# Home page - lists jobs and has link to expert match engine
@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('index'))

    conn = get_db_connection()
    jobs = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()

    return render_template("home.html", jobs=jobs)

# Contact page - simple form to submit inquiries (not functional)
@app.route('/contact')
def contact():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template("contact.html")

# Talent search page - form to input talents and get matched with jobs
@app.route('/find_talent')
def find_talent():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template("talent.html")

@app.route('/job/<int:job_id>')
def job_detail(job_id):
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    job = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    conn.close()

    if not job:
        flash("Job not found!")
        return redirect(url_for('home'))

    return render_template("job_detail.html", job=job)

# Logout route - clears session and redirects to login
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))




# @app.route('/admin')
# def admin_dashboard():
    if not admin_required():
        flash("Admin only")
        return redirect(url_for('home'))

    conn = get_db_connection()

    users = conn.execute("SELECT * FROM users").fetchall()
    diseases = conn.execute("SELECT * FROM diseases").fetchall()

    logs = conn.execute("""
        SELECT logs.*, users.email
        FROM logs JOIN users ON users.id = logs.user_id
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        users=users,
        diseases=diseases,
        logs=logs
    )

# Admin route to delete a disease from the expert system database
@app.route('/admin/delete_disease/<int:id>')
def delete_disease(id):
    if not admin_required():
        return redirect(url_for('home'))

    conn = get_db_connection()
    conn.execute("DELETE FROM diseases WHERE id=?", (id,))
    conn.commit()
    conn.close()

    flash("Disease deleted")
    return redirect(url_for('admin_dashboard'))



# =========================
# START
# =========================

if __name__ == "__main__":
    init_db()
    seed_jobs()
    app.run(debug=True)
