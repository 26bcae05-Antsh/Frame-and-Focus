# Frame & Focus — A Photo Hosting Gallery

**Made by Ananta Sharma** · Kothanpur, Bangalore

> *Frame & Focus — For there's happiness in what I keep.*

Frame & Focus is a college web-development workflow project built to demonstrate how a **public website**, a **backend server**, a **local MySQL database**, and an **admin dashboard** work together as one complete application.

---

## Technologies Used

| Layer | Technology |
| --- | --- |
| **Frontend** | HTML, CSS, JavaScript |
| **Backend** | Python |
| **Database** | MySQL 8.0 (Local Database) |
| **Version Control** | Git & GitHub |

---

## Features

### Public Website (Single Page)
- **Home**: Calm sky-and-leaves hero section with the title **Frame & Focus** and subtitle **A photo hosting gallery**.
- **Categories**: Four collections loaded from MySQL:
  - **Life in Bloom** — Photos of nature, clouds, flowers, and trees.
  - **The Other Side** — Architecture, quiet streets, roads, and everyday places.
  - **Paws & Woofs** — Moments with dogs and furry companions.
  - **Taste of Life** — Food, warm meals, and little bites worth remembering.
- **Gallery**: Filter by category, search by title/location, and click any photograph to view it in a full-size lightbox.
- **About**: Overview of the project and live counts from the database.
- **Contact (Let's Connect)**: Working contact form that saves visitor messages into MySQL.

### Admin Dashboard (Soft & Friendly Theme)
- **Admin Login & Logout**: Username and password login with hashed passwords.
- **Dashboard Overview**: Summary cards showing total photos, categories, messages, and latest upload.
- **Add Photograph**: Upload image files (`PNG`, `JPG`, `JPEG`, `WEBP`, `GIF`, max 8 MB) with live preview.
- **Edit Photograph Details**: Update title, category, photographer, location, description, or replace the image.
- **Delete Photograph**: Safely deletes the database row and image file.
- **Manage Categories**: Add, edit, and delete categories.
- **Contact Messages**: Read and delete messages sent through **Let's Connect**.

---

## Project Folder Structure

```text
frostframe-photo-hosting/
├── app.py                     # Python backend & MySQL connection
├── requirements.txt           # Python dependencies
├── README.md                  # Project overview & setup guide
├── .gitignore                 # Keeps temporary files out of GitHub
├── database/
│   └── schema.sql             # MySQL table definitions (admins, categories, photos, messages)
├── static/
│   ├── css/
│   │   ├── style.css          # Public website styles (soft sky & leaf theme)
│   │   └── admin.css          # Admin login & dashboard styles (soft, friendly theme)
│   ├── js/
│   │   ├── script.js          # Gallery filtering, search, lightbox & contact form
│   │   └── admin.js           # Live image preview, delete confirmation & edit toggle
│   ├── images/
│   │   └── hero-bg.jpg        # Website background image
│   └── uploads/               # Uploaded photographs are stored here
└── templates/
    ├── index.html             # Public single-page website
    ├── login.html             # Admin login page
    ├── admin.html             # Admin dashboard
    ├── add_photo.html         # Add photograph page
    └── edit_photo.html        # Edit photograph page
```

---

## How to Run Locally in VS Code

### 1. Set Your MySQL Password
Open `app.py` and replace `YOUR_MYSQL_PASSWORD` inside `DB_CONFIG` with your local **MySQL Server 8.0** root password:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "frame_and_focus",
    "port": 3306,
}
```

### 2. Install Requirements & Start the Server
Open a terminal in VS Code and run:

```powershell
pip install -r requirements.txt
python app.py
```

When `app.py` starts for the first time, it automatically creates:
- The `frame_and_focus` database in MySQL
- All 4 tables (`admins`, `categories`, `photos`, `messages`)
- The default admin account
- The 4 starter categories

*(You can open **MySQL Workbench 8.0** anytime to inspect the tables and live data!)*

### 3. Open in Your Browser
- **Public Website:** `http://127.0.0.1:5000`
- **Admin Login:** `http://127.0.0.1:5000/admin/login`

#### Default Admin Login (for college demo)
- **Username:** `admin`
- **Password:** `frame123`
