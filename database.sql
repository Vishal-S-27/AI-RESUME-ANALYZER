-- ===========================================
-- AI Resume Analyzer Database
-- ===========================================

CREATE DATABASE IF NOT EXISTS ai_resume_analyzer;

USE ai_resume_analyzer;

-- ===========================================
-- Users Table
-- ===========================================

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================
-- Uploaded Resumes
-- ===========================================

CREATE TABLE resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
    REFERENCES users(id)
    ON DELETE CASCADE
);

-- ===========================================
-- Resume Analysis
-- ===========================================

CREATE TABLE analysis (
    id INT AUTO_INCREMENT PRIMARY KEY,

    resume_id INT NOT NULL,

    candidate_name VARCHAR(100),

    email VARCHAR(100),

    phone VARCHAR(20),

    education TEXT,

    experience TEXT,

    skills TEXT,

    resume_score INT,

    ats_score INT,

    suggestions TEXT,

    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (resume_id)
    REFERENCES resumes(id)
    ON DELETE CASCADE
);