from flask import Flask, request, jsonify, session, render_template, redirect, send_file
from weasyprint import HTML
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from supabase import create_client
import os


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "devnest_secret_key")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
PDF_FOLDER = os.path.join(BASE_DIR, "static", "pdf")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)


# ==========================
# SUPABASE
# ==========================

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY") or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "Missing SUPABASE_URL and SUPABASE_KEY environment variables. "
        "Add them to your local .env/hosting environment before starting DevNest."
    )

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# ==========================
# HELPERS
# ==========================

def get_latest_portfolio(user_id):
    response = (
        supabase.table("portfolios")
        .select("*")
        .eq("user_id", user_id)
        .order("id", desc=True)
        .limit(1)
        .execute()
    )

    rows = response.data or []
    if not rows:
        return None

    row = rows[0]

    # Keep the old tuple layout used by the existing Jinja templates:
    # 0=id, 1=user_id, 2=name, 3=title, 4=about, 5=skills,
    # 6=projects, 7=template, 8=photo
    return (
        row.get("id"),
        row.get("user_id"),
        row.get("name"),
        row.get("title"),
        row.get("about"),
        row.get("skills"),
        row.get("projects"),
        row.get("template"),
        row.get("photo") or "",
    )


def get_user_by_email(email):
    response = (
        supabase.table("users")
        .select("*")
        .eq("email", email)
        .limit(1)
        .execute()
    )

    rows = response.data or []
    return rows[0] if rows else None


# ==========================
# HOME
# ==========================

@app.route("/")
def home():
    return render_template("index.html", username=session.get("username"))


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
    data = request.json or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    hashed_password = generate_password_hash(password)

    try:
        # Check both unique fields first so the user gets a clean message.
        existing_username = (
            supabase.table("users")
            .select("id")
            .eq("username", username)
            .limit(1)
            .execute()
        )
        existing_email = (
            supabase.table("users")
            .select("id")
            .eq("email", email)
            .limit(1)
            .execute()
        )

        if existing_username.data or existing_email.data:
            return jsonify({"error": "Username or email already exists"}), 409

        supabase.table("users").insert({
            "username": username,
            "email": email,
            "password": hashed_password,
        }).execute()

        return jsonify({"message": "Account created"})

    except Exception as e:
        print("SIGNUP ERROR:", e)
        return jsonify({"error": "Something went wrong"}), 500


# ==========================
# LOGIN
# ==========================

@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    try:
        user = get_user_by_email(email)
    except Exception as e:
        print("LOGIN DATABASE ERROR:", e)
        return jsonify({"error": "Database connection failed"}), 500

    if user and check_password_hash(user.get("password", ""), password):
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return jsonify({"message": "Login successful"})

    return jsonify({"error": "Invalid email or password"}), 401


# ==========================
# DASHBOARD
# ==========================

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("dashboard.html", username=session["username"])


# ==========================
# BUILDER
# ==========================

@app.route("/builder")
def builder():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("builder.html", username=session["username"])


# ==========================
# CREATE PORTFOLIO
# ==========================

@app.route("/create_portfolio", methods=["POST"])
def create_portfolio():
    if "user_id" not in session:
        return redirect("/login")

    name = request.form.get("name", "")
    title = request.form.get("title", "")
    about = request.form.get("about", "")
    skills = request.form.get("skills", "")
    projects = request.form.get("projects", "")
    template = request.form.get("template", "Minimal Pro")

    print("SELECTED TEMPLATE:", template)

    file = request.files.get("photo")
    filename = ""

    if file and file.filename:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    try:
        supabase.table("portfolios").insert({
            "user_id": session["user_id"],
            "name": name,
            "title": title,
            "about": about,
            "skills": skills,
            "projects": projects,
            "template": template,
            "photo": filename,
        }).execute()

        return redirect("/portfolio")

    except Exception as e:
        print("PORTFOLIO SAVE ERROR:", e)
        return "Could not save portfolio", 500


# ==========================
# VIEW PORTFOLIO
# ==========================

@app.route("/portfolio")
def portfolio():
    if "user_id" not in session:
        return redirect("/login")

    try:
        portfolio_data = get_latest_portfolio(session["user_id"])
    except Exception as e:
        print("PORTFOLIO LOAD ERROR:", e)
        return "Could not load portfolio", 500

    return render_template("portfolio.html", portfolio=portfolio_data)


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

@app.route("/download_pdf")
def download_pdf():
    if "user_id" not in session:
        return redirect("/login")

    try:
        portfolio_data = get_latest_portfolio(session["user_id"])

        if not portfolio_data:
            return "No portfolio found", 404

        image_path = ""
        photo_name = portfolio_data[8]

        if photo_name:
            photo_path = os.path.join(UPLOAD_FOLDER, photo_name)
            if os.path.exists(photo_path):
                image_path = "file://" + photo_path.replace(os.sep, "/")

        html = render_template(
            "portfolio_pdf.html",
            portfolio=portfolio_data,
            image_path=image_path,
        )

        pdf_file = "DevNest_Portfolio.pdf"
        pdf_path = os.path.join("/tmp", pdf_file)

        HTML(string=html, base_url=BASE_DIR).write_pdf(pdf_path)

        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=pdf_file,
            mimetype="application/pdf",
        )

    except Exception as e:
        print("PDF ERROR:", e)
        return f"PDF ERROR: {e}", 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
