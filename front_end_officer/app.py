import os
import random
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, g, abort, send_from_directory

app = Flask(__name__)
app.secret_key = "supersecretkey"

DATABASE = "officers.db"
DOCS_FOLDER = r"C:\Users\Lavan\Desktop\AskG\documents"

# --- DB utils ---
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS officers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        db.commit()

# --- 2FA & login logic stub (fill as needed) ---
twofa_codes = {}

def send_email_code(email, code):
    # Your SendGrid email sending code here
    pass

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        # Your login logic here:
        # 1) check email/password in DB
        # 2) if ok, generate/send 2FA code
        # 3) verify 2FA code
        # 4) set session['authenticated'] = True
        # For now, let's stub authentication:
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM officers WHERE email = ?", (email,))
        officer = cursor.fetchone()
        if not officer or officer["password"] != password:
            return render_template("login.html", error="Invalid email or password")

        session["email"] = email
        session["authenticated"] = True
        return redirect(url_for("officer_page"))

    return render_template("login.html")

# Recursive folder tree function
def get_folder_tree(path, base_path):
    items = []
    try:
        with os.scandir(path) as it:
            for entry in it:
                if entry.name.startswith('.'):
                    continue
                rel_path = os.path.relpath(entry.path, base_path).replace("\\", "/")
                if entry.is_dir():
                    items.append({
                        "type": "folder",
                        "name": entry.name,
                        "path": rel_path,
                        "children": get_folder_tree(entry.path, base_path)
                    })
                else:
                    items.append({
                        "type": "file",
                        "name": entry.name,
                        "path": rel_path
                    })
    except Exception:
        pass
    return items

# Officer page showing tree and optionally selected file
@app.route("/officer_page")
def officer_page():
    if not session.get("authenticated"):
        return redirect(url_for("login"))

    tree = get_folder_tree(DOCS_FOLDER, DOCS_FOLDER)
    return render_template("officer_page.html", tree=tree, selected_file=None)

@app.route("/officer_page/view/<path:filename>")
def officer_page_view(filename):
    if not session.get("authenticated"):
        return redirect(url_for("login"))

    tree = get_folder_tree(DOCS_FOLDER, DOCS_FOLDER)

    full_path = os.path.join(DOCS_FOLDER, filename)
    if not os.path.isfile(full_path):
        abort(404)

    return render_template("officer_page.html", tree=tree, selected_file=filename)

@app.route("/docs/<path:filename>")
def serve_document(filename):
    if not session.get("authenticated"):
        return redirect(url_for("login"))
    return send_from_directory(DOCS_FOLDER, filename)

if __name__ == "__main__":
    init_db()
    app.run(port=8000, debug=True)
