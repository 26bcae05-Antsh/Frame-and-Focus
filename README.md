# Frame & Focus

> *For there's happiness in what I keep.*

A full-stack photo hosting gallery with a public showcase, category filtering, search, contact form, and session-authenticated admin dashboard — built with Flask, MySQL, and vanilla HTML/CSS/JavaScript.

Made by Ananta Sharma · Kothanpur, Bangalore

## How to Run

### Prerequisites

- Python 3.10+
- MySQL Server 8.0
- Git

### Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/26bcae05-Antsh/Frame-and-Focus.git
   cd Frame-and-Focus
   ```

2. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   pip install Pillow  # required only for create_thumbnails.py
   ```

3. Create a `.env` file in the project root with local MySQL credentials (already listed in `.gitignore`):

   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=frame_and_focus
   DB_PORT=3306
   ```

4. *(Optional)* Regenerate WebP thumbnails from `static/uploads/` into `static/thumbnails/`:

   ```bash
   python create_thumbnails.py
   ```

   Pre-generated thumbnails for the bundled sample images are already included in `static/thumbnails/`.

5. Start the application:

   ```bash
   python app.py
   ```

   On startup, `init_db()` connects to MySQL, creates the `frame_and_focus` database and tables (equivalent to `database/schema.sql`), seeds four starter categories (`Life in Bloom`, `The Other Side`, `Paws & Woofs`, `Taste of Life`), and adds a default admin account if none exists.

   `database/schema.sql` can also be imported manually if preferred.

### Endpoints

| Page | URL |
|---|---|
| Public Gallery | `http://127.0.0.1:5000` |
| Admin Login | `http://127.0.0.1:5000/admin/login` |

Default seeded admin credentials: `admin` / `frame123` (change before any public deployment).

## How It Was Built

| Layer | Technology |
|---|---|
| Backend | Python, Flask, Werkzeug |
| Database | MySQL 8.0 (`mysql-connector-python`) |
| Frontend | HTML5, CSS3, Vanilla JavaScript, Jinja2 |
| Media Processing | Pillow (WebP thumbnails) |

### Backend (`app.py`)

- Single-module Flask app serving both Jinja2-rendered pages and JSON endpoints (`/api/photos`, `/api/categories`, `/api/contact`).
- Lightweight `.env` loader implemented with the Python standard library (no `python-dotenv` dependency).
- Automatic database bootstrap (`init_db()`) managing four MySQL tables:
  - `admins` — administrator accounts with Werkzeug-hashed passwords.
  - `categories` — photo collection metadata.
  - `photos` — titles, descriptions, photographer, location, upload timestamp, filename, and a foreign key to `categories`.
  - `messages` — visitor submissions from the contact form.
- Session-based authentication via a `login_required` decorator protecting all `/admin` routes.
- CRUD routes for photos (`/admin/add`, `/admin/edit/<id>`, `/admin/delete/<id>`), categories (`/admin/categories/...`), and messages (`/admin/messages/delete/<id>`).
- Upload hardening using `secure_filename` with UUID-prefixed filenames, an extension allowlist (`png`, `jpg`, `jpeg`, `webp`, `gif`), and an 8 MB `MAX_CONTENT_LENGTH` limit.
- Blocks deleting categories that still contain photos.

### Frontend (`templates/` & `static/`)

- Single-page public gallery (`index.html`) styled with CSS custom properties, CSS Grid, and responsive media queries (`static/css/style.css`).
- `static/js/script.js` handles navbar scroll state, mobile navigation, debounced live search and category filtering against `/api/photos` (with client-side HTML escaping), a lightbox modal with `Escape`-key closing, and async contact form submissions to `/api/contact`.
- Dedicated admin templates (`login.html`, `admin.html`, `add_photo.html`, `edit_photo.html`) styled with `static/css/admin.css`, paired with `static/js/admin.js` for live image previews, delete confirmations, and inline category editing.

### Image Pipeline (`create_thumbnails.py`)

- Iterates over `static/uploads/`, corrects orientation with `ImageOps.exif_transpose`, resizes images to fit within `700×700`, and saves WebP thumbnails (quality `78`, method `6`) to `static/thumbnails/`.
- Initial gallery renders serve WebP thumbnails with `loading="lazy"` and `decoding="async"`, while the lightbox loads the full-resolution original from `static/uploads/`.

## Roadmap

- [ ] **Automated thumbnail lifecycle** — Generate WebP thumbnails automatically on upload/edit, delete stale thumbnails when photos are removed or replaced, and serve thumbnails in `/api/photos` responses with fallback to originals.
- [ ] **Dependency & config cleanup** — Add `Pillow` to `requirements.txt`, load `SECRET_KEY` after `.env` parsing, and add a `.env.example` template.
- [ ] **Security & production hardening** — Add CSRF protection to forms, introduce an admin password-change flow instead of hardcoded default credentials, validate uploaded image headers beyond extensions, and add a WSGI server setup (e.g., Gunicorn) instead of `debug=True`.
- [ ] **Gallery & UX improvements** — Display photo descriptions in the lightbox, add previous/next lightbox navigation, and support pagination or infinite scroll for larger collections.
- [ ] **Sample data seeding** — Add an optional SQL seed or CLI command linking the bundled images in `static/uploads/`.
- [ ] **Deployment & storage** — Containerize with Docker Compose (Flask + MySQL) and support optional object storage (e.g., S3 or Cloudflare R2) for uploaded media.
