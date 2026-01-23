from flask import Flask, request, render_template, redirect, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "PUT YOUR OWN"
DB = "data.db"


def get_db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


login_manager = LoginManager(app)
login_manager.login_view = "login"

USERNAME = "USER"
PASSWORD_HASH = generate_password_hash("PASSWORD")

class User(UserMixin):
    id = 1

@login_manager.user_loader
def load_user(user_id):
    return User()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == USERNAME and check_password_hash(PASSWORD_HASH, password):
            login_user(User())
            return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/")
@app.route("/home", methods=["GET"])
@login_required
def home():
    return render_template("home.html")


# ---------- EXPENSES ----------
@app.route("/add_expense", methods=["POST"])
def add_expense():
    date = request.form.get("date")
    category = request.form.get("category")
    item = request.form.get("item")
    price = request.form.get("price")

    db = get_db()
    try:
        db.execute(
            "INSERT INTO expenses (datum, kategorija, stvar, cena) VALUES (?, ?, ?, ?)",
            (date, category, item, price)
        )
        db.commit()
    finally:
        db.close()

    return redirect("/")


# ---------- INCOME ----------
@app.route("/add_income", methods=["POST"])
def add_income():
    source = request.form.get("source")
    amount = request.form.get("amount")

    db = get_db()
    try:
        db.execute(
            "INSERT INTO incomes (source, amount) VALUES (?, ?)",
            (source, amount)
        )
        db.commit()
    finally:
        db.close()

    return redirect(url_for("home"))




@app.route("/analitics")
@login_required
def analitics():
    db = sqlite3.connect("data.db")
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    cur.execute("SELECT  datum, kategorija, stvar, cena FROM expenses ORDER BY datum DESC")
    expenses = cur.fetchall()

    db.close()

    return render_template("analitics.html", expenses=expenses)



@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
