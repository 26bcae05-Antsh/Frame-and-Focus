-- ============================================================
-- Frame & Focus - A Photo Hosting Gallery
-- Made by Ananta Sharma
-- Local Database Schema (MySQL 8.0)
-- ============================================================
-- You can run this file in MySQL Workbench if you like,
-- OR just run `python app.py` and it creates everything
-- automatically for you!
-- ============================================================

CREATE DATABASE IF NOT EXISTS frame_and_focus;
USE frame_and_focus;

-- 1. Admin users table (for Admin Dashboard login)
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Categories table
--    Life in Bloom, The Other Side, Paws & Woofs, Taste of Life
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Photographs table (stores details; image files live in static/uploads/)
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
);

-- 4. Contact form messages table (submitted from Public Website)
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL,
    subject VARCHAR(180) DEFAULT 'General Inquiry',
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
