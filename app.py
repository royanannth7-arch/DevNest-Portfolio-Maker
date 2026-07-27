from flask import Flask, request, jsonify, session, render_template, redirect, send_file
from weasyprint import HTML
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os


app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "devnest_secret_key")


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.path.join(BASE_DIR, "database.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
PDF_FOLDER = os.path.join(BASE_DIR, "static", "pdf")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# create folders if missing
try:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(PDF_FOLDER, exist_ok=True)
except:
    pass



# ==========================
# DATABASE SETUP
# ==========================

def init_db():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,

        email TEXT UNIQUE,

        password TEXT

    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS portfolios(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER,

        name TEXT,

        title TEXT,

        about TEXT,

        skills TEXT,

        projects TEXT,

        template TEXT,

        photo TEXT,

        FOREIGN KEY(user_id) REFERENCES users(id)

    )
    """)


    conn.commit()

    conn.close()



# ==========================
# HOME
# ==========================

@app.route("/")
def home():

    return render_template(
        "index.html",
        username=session.get("username")
    )



# ==========================
# PAGE ROUTES
# ==========================

@app.route("/signup")
def signup_page():

    return render_template("signup.html")



@app.route("/update")
def update():

    return render_template("update.html")



@app.route("/login")
def login_page():

    return render_template("login.html")



# ==========================
# SIGNUP
# ==========================

@app.route("/signup", methods=["POST"])
def signup():

    data = request.json

    username = data["username"]
    email = data["email"]
    password = data["password"]

    hashed_password = generate_password_hash(password)

    try:

        conn = sqlite3.connect(DATABASE)

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users(username,email,password)
            VALUES(?,?,?)
            """,
            (
                username,
                email,
                hashed_password
            )
        )

        conn.commit()
        conn.close()

        return jsonify(
            {
                "message":"Account created"
            }
        )


    except sqlite3.IntegrityError:

        return jsonify(
            {
                "error":"Username or email already exists"
            }
        )


    except Exception as e:

        print("SIGNUP ERROR:", e)

        return jsonify(
            {
                "error":"Something went wrong"
            }
        )
# ==========================
# LOGIN
# ==========================

@app.route("/login", methods=["POST"])
def login():

    data = request.json


    email = data["email"]

    password = data["password"]


    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()


    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )


    user = cursor.fetchone()


    conn.close()


    if user and check_password_hash(user[3], password):

        session["user_id"] = user[0]

        session["username"] = user[1]


        return jsonify(
            {
                "message":"Login successful"
            }
        )


    return jsonify(
        {
            "error":"Invalid email or password"
        }
    )



# ==========================
# DASHBOARD
# ==========================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")


    return render_template(
        "dashboard.html",
        username=session["username"]
    )



# ==========================
# BUILDER
# ==========================

@app.route("/builder")
def builder():

    if "user_id" not in session:
        return redirect("/login")


    return render_template(
        "builder.html",
        username=session["username"]
    )
# ==========================
# CREATE PORTFOLIO
# ==========================

@app.route("/create_portfolio", methods=["POST"])
def create_portfolio():

    if "user_id" not in session:
        return redirect("/login")


    name = request.form["name"]

    title = request.form["title"]

    about = request.form["about"]

    skills = request.form["skills"]

    projects = request.form["projects"]

    template = request.form["template"]

    print("SELECTED TEMPLATE:", template)



    file = request.files.get("photo")

    filename = ""


    if file and file.filename:

        filename = secure_filename(file.filename)

        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )



    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()


    cursor.execute(
        """
        INSERT INTO portfolios
        (
        user_id,
        name,
        title,
        about,
        skills,
        projects,
        template,
        photo
        )

        VALUES(?,?,?,?,?,?,?,?)
        """,
        (
        session["user_id"],
        name,
        title,
        about,
        skills,
        projects,
        template,
        filename
        )
    )


    conn.commit()

    conn.close()


    return redirect("/portfolio")
# ==========================
# VIEW PORTFOLIO
# ==========================

@app.route("/portfolio")
def portfolio():

    if "user_id" not in session:
        return redirect("/login")


    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()


    cursor.execute(
        """
        SELECT *
        FROM portfolios
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 1
        """,
        (session["user_id"],)
    )


    portfolio = cursor.fetchone()


    conn.close()


    return render_template(
        "portfolio.html",
        portfolio=portfolio
    )



# ==========================
# EXPORT PAGE
# ==========================

@app.route("/export")
def export_page():

    if "user_id" not in session:
        return redirect("/login")


    return render_template("export.html")



# ==========================
# DOWNLOAD PDF
# ==========================

# ==========================
# DOWNLOAD PDF
# ==========================

@app.route("/download_pdf")
def download_pdf():

    if "user_id" not in session:
        return redirect("/login")

    try:

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM portfolios
            WHERE user_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (session["user_id"],)
        )

        portfolio = cursor.fetchone()

        conn.close()


        if not portfolio:
            return "No portfolio found"


        html = render_template(
            "portfolio.html",
            portfolio=portfolio
        )


        pdf_file = "DevNest_Portfolio.pdf"


        pdf_path = os.path.join(
            "/tmp",
            pdf_file
        )


        HTML(
            string=html
        ).write_pdf(pdf_path)


        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=pdf_file
        )


    except Exception as e:

        print("PDF ERROR:", e)

        return f"PDF ERROR: {e}", 500
#===========================
# START SERVER
# ==========================

init_db()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000
    )