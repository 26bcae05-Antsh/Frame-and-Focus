# ============================================================
# Frame & Focus - A Photo Hosting Gallery
# Made by Ananta Sharma
# Frontend: HTML, CSS, JavaScript
# Backend:  Python
# Database: MySQL (local database)
# ============================================================

import os
import sys
import uuid
from functools import wraps
import mysql.connector
from mysql.connector import Error
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# Create the Python web application
app = Flask(__name__)

# Secret key keeps admin login sessions safe.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "frame-and-focus-secret-2026")

# Load local settings from .env file if it exists (keeps your password out of GitHub)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())

# ------------------------------------------------------------
# MySQL Database Settings
# Reads DB_PASSWORD from your local .env file (which is ignored by Git).
# ------------------------------------------------------------
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "YOUR_MYSQL_PASSWORD"),
    "database": os.environ.get("DB_NAME", "frame_and_focus"),
    "port": int(os.environ.get("DB_PORT", 3306)),
}

# Folder paths for uploaded images
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB upload limit

# Only allow safe image file formats
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}


# -------------------- Helper Functions --------------------

def allowed_file(filename):
    """Check if the uploaded file has an allowed image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_db_connection(use_database=True):
    """Open a connection to the local MySQL database."""
    config = dict(DB_CONFIG)
    if not use_database:
        config.pop("database", None)
    return mysql.connector.connect(**config)


def login_required(view_function):
    """Protect admin pages so only logged-in administrators can open them."""
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to open the admin dashboard.", "info")
            return redirect(url_for("admin_login"))
        return view_function(*args, **kwargs)
    return wrapped_view


def save_uploaded_image(file_obj):
    """Validate and save an uploaded image with a unique safe filename."""
    original_name = secure_filename(file_obj.filename)
    unique_name = f"{uuid.uuid4().hex[:8]}_{original_name}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file_obj.save(save_path)
    return unique_name


def delete_image_file(filename):
    """Remove an image file from static/uploads if it exists."""
    if not filename:
        return
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass


def init_db():
    """Create the MySQL database, tables, default admin, and categories on first run."""
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # 1. Connect to MySQL server first and make sure the database exists
    try:
        server_conn = get_db_connection(use_database=False)
        server_cursor = server_conn.cursor()
        server_cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        server_conn.commit()
        server_cursor.close()
        server_conn.close()
    except Error as err:
        print("\n[!] Could not connect to MySQL.")
        print(f"    Details: {err}")
        print("    Please check that:")
        print("      1. MySQL Server 8.0 is running on your computer.")
        print("      2. DB_CONFIG['password'] in app.py matches your MySQL root password.\n")
        return False

    # 2. Connect to our database and create the 4 tables
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(100) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
            description VARCHAR(255) DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS photos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(150) NOT NULL,
            description TEXT,
            category_id INT NOT NULL,
            photographer VARCHAR(120) DEFAULT 'Ananta Sharma',
            location VARCHAR(150) DEFAULT '',
            filename VARCHAR(255) NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(120) NOT NULL,
            email VARCHAR(150) NOT NULL,
            subject VARCHAR(180) DEFAULT 'General Inquiry',
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 3. Add a default admin account if none exists yet
    cursor.execute("SELECT COUNT(*) AS total FROM admins")
    if cursor.fetchone()["total"] == 0:
        default_password_hash = generate_password_hash("frame123")
        cursor.execute(
            "INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
            ("admin", default_password_hash),
        )

    # 4. Add the 4 starter categories if none exist yet
    cursor.execute("SELECT COUNT(*) AS total FROM categories")
    if cursor.fetchone()["total"] == 0:
        starter_categories = [
            ("Life in Bloom", "Photos of nature, clouds, flowers, and trees."),
            ("The Other Side", "Architecture, quiet streets, roads, and everyday places."),
            ("Paws & Woofs", "Moments with dogs and furry companions."),
            ("Taste of Life", "Food, warm meals, and little bites worth remembering."),
        ]
        cursor.executemany(
            "INSERT INTO categories (name, description) VALUES (%s, %s)",
            starter_categories,
        )

    conn.commit()
    cursor.close()
    conn.close()
    return True


# -------------------- Public Website Routes --------------------

@app.route("/")
def index():
    """Render the single-page public website with categories and photos."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.id, c.name, c.description, COUNT(p.id) AS photo_count
        FROM categories c
        LEFT JOIN photos p ON c.id = p.category_id
        GROUP BY c.id
        ORDER BY c.id ASC
    """)
    categories = cursor.fetchall()

    cursor.execute("""
        SELECT
            p.id, p.title, p.description, p.category_id, p.photographer,
            p.location, p.filename,
            DATE_FORMAT(p.uploaded_at, '%Y-%m-%d') AS uploaded_at,
            c.name AS category_name
        FROM photos p
        JOIN categories c ON p.category_id = c.id
        ORDER BY p.uploaded_at DESC, p.id DESC
    """)
    photos = cursor.fetchall()

    cursor.close()
    conn.close()

    for photo in photos:
        photo["thumbnail"] = (
            os.path.splitext(photo["filename"])[0] + ".webp"
            )

    return render_template(
         "index.html",
          categories=categories,
          photos=photos,
          total_photos=len(photos),
          total_categories=len(categories),
    )


@app.route("/api/photos")
def api_photos():
    """Return photos as JSON (supports ?category=ID and ?search=TEXT)."""
    category_id = request.args.get("category", "").strip()
    search_text = request.args.get("search", "").strip()

    sql = """
        SELECT
            p.id, p.title, p.description, p.category_id, p.photographer,
            p.location, p.filename,
            DATE_FORMAT(p.uploaded_at, '%Y-%m-%d') AS uploaded_at,
            c.name AS category_name
        FROM photos p
        JOIN categories c ON p.category_id = c.id
        WHERE 1=1
    """
    params = []

    if category_id and category_id != "all":
        sql += " AND p.category_id = %s"
        params.append(category_id)

    if search_text:
        like_term = f"%{search_text}%"
        sql += " AND (p.title LIKE %s OR p.description LIKE %s OR p.location LIKE %s OR p.photographer LIKE %s)"
        params.extend([like_term, like_term, like_term, like_term])

    sql += " ORDER BY p.uploaded_at DESC, p.id DESC"

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(rows)


@app.route("/api/categories")
def api_categories():
    """Return categories with photo counts as JSON."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.id, c.name, c.description, COUNT(p.id) AS photo_count
        FROM categories c
        LEFT JOIN photos p ON c.id = p.category_id
        GROUP BY c.id
        ORDER BY c.id ASC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(rows)


@app.route("/api/contact", methods=["POST"])
def api_contact():
    """Save a contact message from the public website into the MySQL database."""
    data = request.get_json(silent=True) or request.form
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    subject = (data.get("subject") or "General Inquiry").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify({
            "success": False,
            "message": "Please fill in your name, email, and message.",
        }), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
        (name, email, subject, message),
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Thank you for reaching out! Your message has been saved.",
    })


# -------------------- Admin Login / Logout Routes --------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Show admin login page and verify credentials."""
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admins WHERE username = %s", (username,))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()

        if admin and check_password_hash(admin["password_hash"], password):
            session["admin_logged_in"] = True
            session["admin_username"] = admin["username"]
            flash("Welcome back, " + admin["username"] + ".", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid username or password. Please try again.", "error")

    return render_template("login.html")


@app.route("/admin/logout")
def admin_logout():
    """Log out the administrator and clear the session."""
    session.clear()
    flash("You have been logged out safely.", "info")
    return redirect(url_for("admin_login"))


# -------------------- Admin Dashboard Routes --------------------

@app.route("/admin")
@login_required
def admin_dashboard():
    """Main admin dashboard showing stats, photos, categories, and messages."""
    selected_category = request.args.get("category", "all").strip()
    search_query = request.args.get("q", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Load categories with photo counts
    cursor.execute("""
        SELECT c.id, c.name, c.description, COUNT(p.id) AS photo_count
        FROM categories c
        LEFT JOIN photos p ON c.id = p.category_id
        GROUP BY c.id
        ORDER BY c.id ASC
    """)
    categories = cursor.fetchall()

    # Load photos (with optional filter and search)
    sql = """
        SELECT
            p.id, p.title, p.description, p.category_id, p.photographer,
            p.location, p.filename,
            DATE_FORMAT(p.uploaded_at, '%Y-%m-%d') AS uploaded_at,
            c.name AS category_name
        FROM photos p
        JOIN categories c ON p.category_id = c.id
        WHERE 1=1
    """
    params = []

    if selected_category and selected_category != "all":
        sql += " AND p.category_id = %s"
        params.append(selected_category)

    if search_query:
        like_term = f"%{search_query}%"
        sql += " AND (p.title LIKE %s OR p.location LIKE %s OR p.photographer LIKE %s)"
        params.extend([like_term, like_term, like_term])

    sql += " ORDER BY p.uploaded_at DESC, p.id DESC"
    cursor.execute(sql, params)
    photos = cursor.fetchall()

    # Load summary counts
    cursor.execute("SELECT COUNT(*) AS total FROM photos")
    total_photos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM categories")
    total_categories = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM messages")
    total_messages = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT title, DATE_FORMAT(uploaded_at, '%Y-%m-%d') AS uploaded_at
        FROM photos
        ORDER BY uploaded_at DESC, id DESC
        LIMIT 1
    """)
    latest_row = cursor.fetchone()

    # Load visitor messages from the Contact section
    cursor.execute("""
        SELECT id, name, email, subject, message,
               DATE_FORMAT(created_at, '%Y-%m-%d') AS created_at
        FROM messages
        ORDER BY created_at DESC, id DESC
    """)
    messages = cursor.fetchall()

    cursor.close()
    conn.close()

    stats = {
        "total_photos": total_photos,
        "total_categories": total_categories,
        "total_messages": total_messages,
        "latest_title": latest_row["title"] if latest_row else "No uploads yet",
        "latest_date": latest_row["uploaded_at"] if latest_row else "Ready when you are",
    }

    return render_template(
        "admin.html",
        admin_username=session.get("admin_username", "admin"),
        stats=stats,
        photos=photos,
        categories=categories,
        messages=messages,
        selected_category=selected_category,
        search_query=search_query,
    )


@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_photo():
    """Upload a new photograph and save its details in MySQL."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM categories ORDER BY id ASC")
    categories = cursor.fetchall()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category_id = request.form.get("category_id", "").strip()
        photographer = request.form.get("photographer", "Ananta Sharma").strip() or "Ananta Sharma"
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        image_file = request.files.get("image")

        if not title or not category_id:
            flash("Please add a title and choose a category.", "error")
        elif not image_file or image_file.filename == "":
            flash("Please choose an image file to upload.", "error")
        elif not allowed_file(image_file.filename):
            flash("Please upload a PNG, JPG, JPEG, WEBP, or GIF image.", "error")
        else:
            saved_filename = save_uploaded_image(image_file)
            cursor.execute(
                """
                INSERT INTO photos (title, description, category_id, photographer, location, filename)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (title, description, category_id, photographer, location, saved_filename),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Photograph added to your gallery!", "success")
            return redirect(url_for("admin_dashboard"))

    cursor.close()
    conn.close()
    return render_template(
        "add_photo.html",
        admin_username=session.get("admin_username", "admin"),
        categories=categories,
    )


@app.route("/admin/edit/<int:photo_id>", methods=["GET", "POST"])
@login_required
def edit_photo(photo_id):
    """Edit an existing photograph's details (and optionally replace the image)."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM photos WHERE id = %s", (photo_id,))
    photo = cursor.fetchone()

    if not photo:
        cursor.close()
        conn.close()
        flash("Photograph not found.", "error")
        return redirect(url_for("admin_dashboard"))

    cursor.execute("SELECT * FROM categories ORDER BY id ASC")
    categories = cursor.fetchall()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category_id = request.form.get("category_id", "").strip()
        photographer = request.form.get("photographer", "Ananta Sharma").strip() or "Ananta Sharma"
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        new_image = request.files.get("image")

        if not title or not category_id:
            flash("Title and category cannot be empty.", "error")
        else:
            filename_to_keep = photo["filename"]

            if new_image and new_image.filename != "":
                if not allowed_file(new_image.filename):
                    cursor.close()
                    conn.close()
                    flash("Please upload a PNG, JPG, JPEG, WEBP, or GIF image.", "error")
                    return render_template(
                        "edit_photo.html",
                        admin_username=session.get("admin_username", "admin"),
                        photo=photo,
                        categories=categories,
                    )
                old_filename = photo["filename"]
                filename_to_keep = save_uploaded_image(new_image)
                delete_image_file(old_filename)

            cursor.execute(
                """
                UPDATE photos
                SET title = %s, description = %s, category_id = %s, photographer = %s, location = %s, filename = %s
                WHERE id = %s
                """,
                (title, description, category_id, photographer, location, filename_to_keep, photo_id),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Changes saved!", "success")
            return redirect(url_for("admin_dashboard"))

    cursor.close()
    conn.close()
    return render_template(
        "edit_photo.html",
        admin_username=session.get("admin_username", "admin"),
        photo=photo,
        categories=categories,
    )


@app.route("/admin/delete/<int:photo_id>", methods=["POST"])
@login_required
def delete_photo(photo_id):
    """Delete a photograph record from MySQL and remove its image file."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT filename FROM photos WHERE id = %s", (photo_id,))
    photo = cursor.fetchone()

    if photo:
        cursor.execute("DELETE FROM photos WHERE id = %s", (photo_id,))
        conn.commit()
        delete_image_file(photo["filename"])
        flash("Photograph removed from your gallery.", "success")
    else:
        flash("Photograph not found.", "error")

    cursor.close()
    conn.close()
    return redirect(url_for("admin_dashboard"))


# -------------------- Category Management Routes --------------------

@app.route("/admin/categories/add", methods=["POST"])
@login_required
def add_category():
    """Add a new photo category."""
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("Category name cannot be empty.", "error")
        return redirect(url_for("admin_dashboard") + "#categories")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO categories (name, description) VALUES (%s, %s)",
            (name, description),
        )
        conn.commit()
        flash(f"Category '{name}' added!", "success")
    except Error:
        flash(f"Category '{name}' already exists.", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("admin_dashboard") + "#categories")


@app.route("/admin/categories/edit/<int:category_id>", methods=["POST"])
@login_required
def edit_category(category_id):
    """Update a category's name or description."""
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()

    if not name:
        flash("Category name cannot be empty.", "error")
        return redirect(url_for("admin_dashboard") + "#categories")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE categories SET name = %s, description = %s WHERE id = %s",
            (name, description, category_id),
        )
        conn.commit()
        flash("Category updated!", "success")
    except Error:
        flash("Another category already uses that name.", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for("admin_dashboard") + "#categories")


@app.route("/admin/categories/delete/<int:category_id>", methods=["POST"])
@login_required
def delete_category(category_id):
    """Delete a category only if no photos are currently assigned to it."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) AS total FROM photos WHERE category_id = %s", (category_id,))
    count = cursor.fetchone()["total"]

    if count > 0:
        flash(
            f"Cannot delete this category while {count} photo(s) are inside it. Move or delete those photos first.",
            "error",
        )
    else:
        cursor.execute("DELETE FROM categories WHERE id = %s", (category_id,))
        conn.commit()
        flash("Category deleted.", "success")

    cursor.close()
    conn.close()
    return redirect(url_for("admin_dashboard") + "#categories")


@app.route("/admin/messages/delete/<int:message_id>", methods=["POST"])
@login_required
def delete_message(message_id):
    """Delete a contact message from the admin dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE id = %s", (message_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Message deleted.", "success")
    return redirect(url_for("admin_dashboard") + "#messages")


# Friendly message if an uploaded image is larger than 8 MB
@app.errorhandler(413)
def file_too_large(error):
    flash("That image is too large. Please pick a photo under 8 MB.", "error")
    return redirect(request.referrer or url_for("add_photo"))


if __name__ == "__main__":
    if init_db():
        print("Starting Frame & Focus (by Ananta Sharma)...")
        print("Open http://127.0.0.1:5000 in your browser!")
        app.run(debug=True)
    else:
        sys.exit(1)
