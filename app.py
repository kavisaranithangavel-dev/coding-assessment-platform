import os
from functools import wraps
from flask import Flask, render_template, request, redirect, session, jsonify, flash, abort, Response
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from problems import PROBLEMS

app = Flask(__name__, template_folder='.', static_folder='.', static_url_path='')
url = os.getenv("DATABASE_URL", "sqlite:///local.db").replace("postgres://", "postgresql://", 1)
app.config.update(SQLALCHEMY_DATABASE_URI=url, SESSION_COOKIE_SAMESITE="Lax",
                  SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-me"))
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    problem = db.Column(db.String(40), nullable=False)
    code = db.Column(db.Text, nullable=False)
    passed = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    created = db.Column(db.DateTime, server_default=db.func.now())
    user = db.relationship(User)

with app.app_context():
    db.create_all()

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not db.session.get(User, session.get("uid", 0)):
            return redirect("/login")
        return view(*args, **kwargs)
    return wrapped

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["name"].strip()[:40]
        pw = request.form["password"]
        user = User.query.filter_by(name=name).first()
        if request.form["action"] == "register":
            if user or not name or len(pw) < 6:
                flash("Pick an unused name and a password of 6 or more characters.")
                return redirect("/login")
            user = User(name=name, password=generate_password_hash(pw))
            db.session.add(user)
            db.session.commit()
        elif not user or not check_password_hash(user.password, pw):
            flash("Name or password is wrong.")
            return redirect("/login")
        session["uid"] = user.id
        return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
@login_required
def home():
    best = {}
    for s in Submission.query.filter_by(user_id=session["uid"]):
        best[s.problem] = max(best.get(s.problem, 0), s.passed)
    return render_template("home.html", problems=PROBLEMS, best=best)

@app.route("/problem/<slug>")
@login_required
def problem(slug):
    if slug not in PROBLEMS:
        abort(404)
    return render_template("problem.html", slug=slug, p=PROBLEMS[slug])

@app.post("/submit/<slug>")
@login_required
def submit(slug):
    if slug not in PROBLEMS:
        abort(404)
    data = request.get_json()
    total = len(PROBLEMS[slug]["tests"])
    passed = max(0, min(int(data["passed"]), total))
    db.session.add(Submission(user_id=session["uid"], problem=slug,
                              code=str(data["code"])[:10000], passed=passed, total=total))
    db.session.commit()
    return jsonify(ok=True)

@app.route("/admin")
def admin():
    secret = os.getenv("ADMIN_PASSWORD")
    auth = request.authorization
    if not secret or not auth or auth.password != secret:
        return Response("Admin password required", 401, {"WWW-Authenticate": 'Basic realm="admin"'})
    rows = Submission.query.order_by(Submission.id.desc()).limit(200).all()
    return render_template("admin.html", rows=rows, problems=PROBLEMS)

if __name__ == "__main__":
    app.run(debug=True)
