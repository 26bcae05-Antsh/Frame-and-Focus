# Frame & Focus — A Photo Hosting Gallery

**Made by Ananta Sharma** · Kothanpur, Bangalore

> *Frame & Focus — For there's happiness in what I keep.*

Frame & Focus is a college web-development project demonstrating the integration of a public-facing website, Python backend, MySQL database, and administrator dashboard into one complete web application.

The project allows visitors to explore photographs, browse collections, search the gallery, and contact the administrator. The administrator can manage photographs, categories, and visitor messages through a dedicated dashboard.

---

## Technologies Used

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | MySQL 8.0 |
| Database Connector | MySQL Connector/Python |
| Image Optimisation | Pillow, WebP |
| Version Control | Git & GitHub |

---

## Features

### 1. Public Website (Single Page)

- **Home:** A calm sky-and-leaves hero section featuring the title Frame & Focus.
- **Categories:** Four photograph collections loaded from MySQL:
  - **Life in Bloom** — Nature, clouds, flowers, and trees.
  - **The Other Side** — Architecture, quiet streets, roads, and everyday places.
  - **Paws & Woofs** — Dogs and furry companions.
  - **Taste of Life** — Food, meals, and little bites worth remembering.
- **Gallery:** Filter photographs by category and search by title or location.
- **Lightbox:** Open photographs in a full-size viewing interface.
- **About:** Project information and live database statistics.
- **Contact (Let's Connect):** A contact form that stores visitor messages in MySQL.

### 2. Admin Dashboard

- **Authentication:** Admin login and logout with hashed passwords.
- **Dashboard Overview:** Summary of photographs, categories, messages, and latest uploads.
- **Add Photographs:** Upload PNG, JPG, JPEG, WEBP, and GIF images (maximum 8 MB).
- **Live Preview:** Preview photographs before uploading.
- **Edit Photographs:** Update titles, categories, photographer names, locations, descriptions, and images.
- **Delete Photographs:** Remove photograph records and their associated image files.
- **Manage Categories:** Add, edit, and delete photograph categories.
- **Contact Messages:** Read and delete visitor messages.

### 3. Image Optimisation

- Generates lightweight WebP thumbnails from original photographs.
- Stores thumbnails separately in `static/thumbnails/`.
- Uses optimised thumbnails for gallery previews to reduce loading time and improve scrolling performance.
- Retains original photographs in `static/uploads/` for full-size viewing.

---

## Project Folder Structure

```text
Frame-and-Focus/
├── app.py                     # Flask backend and MySQL connection
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .gitignore                 # Excludes secrets and temporary files
├── create_thumbnails.py       # WebP thumbnail generation
│
├── database/
│   └── schema.sql             # MySQL database schema
│
├── static/
│   ├── css/
│   │   ├── style.css          # Public website styling
│   │   └── admin.css          # Admin dashboard styling
│   │
│   ├── js/
│   │   ├── script.js          # Gallery and contact interactions
│   │   └── admin.js           # Admin dashboard interactions
│   │
│   ├── images/
│   │   └── hero-bg.jpg        # Hero background image
│   │
│   ├── uploads/               # Original photographs
│   └── thumbnails/            # Optimised WebP thumbnails
│
└── templates/
    ├── index.html
    ├── login.html
    ├── admin.html
    ├── add_photo.html
    └── edit_photo.html
```

---

## Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.10 or later
- MySQL Server 8.0
- Git
- Visual Studio Code (recommended)

### 1. Clone the GitHub Repository

```bash
git clone https://github.com/26bcae05-Antsh/Frame-and-Focus.git
cd Frame-and-Focus
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a file named `.env` in the project root directory.

Add your own MySQL configuration:

```env
DB_HOST=127.0.0.1
DB_USER=frame_app
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=frame_and_focus
DB_PORT=3306
```

Replace `YOUR_MYSQL_PASSWORD` with the password configured for your MySQL application user.

**Important:** Never upload `.env` to GitHub. It is excluded through `.gitignore`.

### 4. Configure MySQL Database

Make sure your MySQL server is running and that the configured database user has the required privileges.

The application uses the database:

```text
frame_and_focus
```

The database schema is provided in:

```text
database/schema.sql
```

To create the database tables manually, execute the SQL file using MySQL:

```bash
mysql -u frame_app -p < database/schema.sql
```

The application also includes database initialisation logic.

### 5. Generate Image Thumbnails

To generate optimised WebP thumbnails, run:

```bash
python create_thumbnails.py
```

The generated thumbnails are stored in:

```text
static/thumbnails/
```

Original photographs remain in:

```text
static/uploads/
```

### 6. Start the Flask Application

Run:

```bash
python app.py
```

The application starts on port 5000.

---

## Access the Website

Once the Flask server is running, open your browser.

| Page | URL |
|---|---|
| Public Website | http://127.0.0.1:5000 |
| Admin Login | http://127.0.0.1:5000/admin/login |

### Admin Login

For the initial college demonstration, the application provides a default administrator account:

- **Username:** `admin`
- **Password:** `frame123`

Change the default password before deploying the application publicly.

---

## Database Structure

The application uses MySQL with four main tables:

| Table | Purpose |
|---|---|
| `admins` | Stores administrator account information and password hashes. |
| `categories` | Stores photograph collection categories. |
| `photos` | Stores photograph details and image filenames. |
| `messages` | Stores visitor contact form submissions. |

The database schema is available in `database/schema.sql`.

---

## Version Control and Source Code

The project source code is maintained using Git and GitHub.

**GitHub Repository:**  
https://github.com/26bcae05-Antsh/Frame-and-Focus

The repository contains the frontend, backend, database schema, templates, image optimisation script, and required static assets.

The repository is public so that mentors and reviewers can access the source code.

---

## Project Objective

The primary objective of Frame & Focus is to demonstrate practical understanding of full-stack web development, including:

- Frontend website development.
- Backend programming using Python and Flask.
- Database connectivity and CRUD operations using MySQL.
- Administrator authentication and content management.
- Image uploading and optimisation.
- Version control and source code management using Git and GitHub.

**Frame & Focus — For there's happiness in what I keep.**
