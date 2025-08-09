# import os
# import random
# import sqlite3
# from flask import Flask, render_template, request, redirect, url_for, session, g
# from sendgrid import SendGridAPIClient
# from sendgrid.helpers.mail import Mail

# app = Flask(__name__)
# app.secret_key = "supersecretkey"  # Change for production

# DATABASE = 'users.db'

# # --------------- DATABASE UTILS -----------------

# def get_db():
#     db = getattr(g, '_database', None)
#     if db is None:
#         db = g._database = sqlite3.connect(DATABASE)
#         db.row_factory = sqlite3.Row
#     return db

# @app.teardown_appcontext
# def close_connection(exception):
#     db = getattr(g, '_database', None)
#     if db is not None:
#         db.close()

# def init_db():
#     with app.app_context():
#         db = get_db()
#         cursor = db.cursor()
#         cursor.execute('''
#             CREATE TABLE IF NOT EXISTS users (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 name TEXT NOT NULL,
#                 address TEXT NOT NULL,
#                 nic TEXT NOT NULL,
#                 email TEXT NOT NULL UNIQUE,
#                 password TEXT NOT NULL
#             )
#         ''')
#         db.commit()

# # --------------- SENDGRID EMAIL -----------------

# def send_email_code(email, code):
#     message = Mail(
#         from_email="lavanbalendran7@gmail.com",
#         to_emails=email,
#         subject="Your 2FA Verification Code",
#         html_content=f"<p>Your verification code is: <strong>{code}</strong></p>"
#     )
#     try:
#         sg = SendGridAPIClient(os.environ.get("SENDGRID_API_KEY"))
#         response = sg.send(message)
#         print(f"✅ Email sent to {email}, status: {response.status_code}")
#     except Exception as e:
#         print(f"❌ Error sending email: {e}")

# # ------------- In-memory 2FA storage -------------

# twofa_codes = {}

# # ------------- ROUTES -----------------------------

# @app.route("/")
# def home():
#     return render_template("home.html")

# @app.route("/signup", methods=["GET", "POST"])
# def signup():
#     error = None
#     success = None
#     if request.method == "POST":
#         name = request.form["name"].strip()
#         address = request.form["address"].strip()
#         nic = request.form["nic"].strip()
#         email = request.form["email"].strip()
#         password = request.form["password"]
#         confirm_password = request.form["confirm_password"]

#         if password != confirm_password:
#             error = "Passwords do not match! Please try again."
#         else:
#             db = get_db()
#             cursor = db.cursor()
#             cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
#             if cursor.fetchone():
#                 error = "User already exists! Please log in."
#             else:
#                 cursor.execute(
#                     "INSERT INTO users (name, address, nic, email, password) VALUES (?, ?, ?, ?, ?)",
#                     (name, address, nic, email, password)
#                 )
#                 db.commit()
#                 success = "Signup successful! Please log in."
#     return render_template("signup.html", error=error, success=success)

# @app.route("/login", methods=["GET", "POST"])
# def login():
#     error = None
#     show_2fa = False
#     email = None

#     if request.method == "POST":
#         if "code" in request.form:
#             # User submitted 2FA code
#             code = request.form["code"]
#             email = session.get("email")

#             if email and twofa_codes.get(email) == code:
#                 session["authenticated"] = True
#                 twofa_codes.pop(email, None)  # Remove code after successful auth
#                 return redirect(url_for("chatbot"))
#             else:
#                 error = "Invalid 2FA code! Please try again."
#                 show_2fa = True
#         else:
#             # User submitted email + password
#             email = request.form["email"].strip()
#             password = request.form["password"]

#             db = get_db()
#             cursor = db.cursor()
#             cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
#             user = cursor.fetchone()

#             if not user or user["password"] != password:
#                 error = "Invalid credentials!"
#             else:
#                 # Generate 6-digit 2FA code
#                 code = str(random.randint(100000, 999999))
#                 twofa_codes[email] = code

#                 # Send code via SendGrid
#                 send_email_code(email, code)

#                 session["email"] = email
#                 show_2fa = True

#     return render_template("login.html", error=error, show_2fa=show_2fa, email=email)

# @app.route("/chatbot")
# def chatbot():
#     if not session.get("authenticated"):
#         return redirect(url_for("login"))
#     return render_template("chatbot.html")

# if __name__ == "__main__":
#     init_db()
#     app.run(debug=True)
import os
import random
import sqlite3
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, g, flash, jsonify
)
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change for production

DATABASE = 'users.db'
UPLOAD_BASE = r"C:\Users\Lavan\Desktop\AskG\documents"

# --------------- DATABASE UTILS -----------------

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                nic TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        ''')
        db.commit()

# --------------- SENDGRID EMAIL -----------------

def send_email_code(email, code):
    message = Mail(
        from_email="lavanbalendran7@gmail.com",
        to_emails=email,
        subject="Your 2FA Verification Code",
        html_content=f"<p>Your verification code is: <strong>{code}</strong></p>"
    )
    try:
        sg = SendGridAPIClient(os.environ.get("SENDGRID_API_KEY"))
        response = sg.send(message)
        print(f"✅ Email sent to {email}, status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error sending email: {e}")

# ------------- In-memory 2FA storage -------------

twofa_codes = {}

# ------------- ROUTES -----------------------------

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    success = None
    if request.method == "POST":
        name = request.form["name"].strip()
        address = request.form["address"].strip()
        nic = request.form["nic"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            error = "Passwords do not match! Please try again."
        else:
            db = get_db()
            cursor = db.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            if cursor.fetchone():
                error = "User already exists! Please log in."
            else:
                cursor.execute(
                    "INSERT INTO users (name, address, nic, email, password) VALUES (?, ?, ?, ?, ?)",
                    (name, address, nic, email, password)
                )
                db.commit()
                success = "Signup successful! Please log in."
    return render_template("signup.html", error=error, success=success)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    show_2fa = False
    email = None

    if request.method == "POST":
        if "code" in request.form:
            # User submitted 2FA code
            code = request.form["code"]
            email = session.get("email")

            if email and twofa_codes.get(email) == code:
                session["authenticated"] = True
                twofa_codes.pop(email, None)  # Remove code after successful auth
                return redirect(url_for("chatbot"))
            else:
                error = "Invalid 2FA code! Please try again."
                show_2fa = True
        else:
            # User submitted email + password
            email = request.form["email"].strip()
            password = request.form["password"]

            db = get_db()
            cursor = db.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()

            if not user or user["password"] != password:
                error = "Invalid credentials!"
            else:
                # Generate 6-digit 2FA code
                code = str(random.randint(100000, 999999))
                twofa_codes[email] = code

                # Send code via SendGrid
                send_email_code(email, code)

                session["email"] = email
                show_2fa = True

    return render_template("login.html", error=error, show_2fa=show_2fa, email=email)

@app.route("/chatbot")
def chatbot():
    if not session.get("authenticated"):
        return redirect(url_for("login"))
    return render_template("chatbot.html")

# --------------- FILE UPLOAD ----------------------

@app.route("/upload_file", methods=["POST"])
def upload_file():
    if not session.get("authenticated"):
        return jsonify({"error": "Unauthorized"}), 401

    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    email = session.get("email")
    if not email:
        return jsonify({"error": "Unauthorized"}), 401

    # Get username from DB
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT name FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 400

    username = user["name"].replace(" ", "_")

    user_folder = os.path.join(UPLOAD_BASE, username)
    os.makedirs(user_folder, exist_ok=True)

    filepath = os.path.join(user_folder, file.filename)
    file.save(filepath)

    return jsonify({"message": f"File '{file.filename}' uploaded successfully."})

# ---------------- MAIN -----------------------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
